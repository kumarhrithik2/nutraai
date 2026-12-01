from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from asgiref.sync import sync_to_async
from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import ApiError
from apps.assessments import services as assessment_services
from apps.catalog import services as catalog_services

from .models import (
    Membership,
    Notification,
    NutrientReference,
    PersonalizedWellnessPlan,
    WellnessActivity,
    WellnessActivityCompletion,
    WellnessConditionMapping,
    UserPreferences,
    WeeklyWellnessReport,
)


def json_safe(value):
    """Recursively convert non-JSON-native values to JSON-compatible types.

    Decimal -> int (if whole number) or float (preserving precision)
    dict -> dict with recursively converted values
    list -> list with recursively converted values
    Other types -> returned as-is (already JSON-compatible)
    """
    if isinstance(value, Decimal):
        # Preserve precision: whole numbers as int, fractional as float
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [json_safe(v) for v in value]
    return value


async def get_or_create_membership(user):
    obj, _ = await Membership.objects.aget_or_create(user=user)
    return obj


async def select_plan(user, plan: str):
    if plan not in {Membership.Plan.FREE, Membership.Plan.MONTHLY, Membership.Plan.YEARLY}:
        raise ApiError("Invalid plan.", code="invalid_plan", status_code=400)
    obj, _ = await Membership.objects.aget_or_create(user=user)
    obj.plan = plan
    obj.status = "active"
    if plan == Membership.Plan.MONTHLY:
        obj.renewed_at = timezone.now() + timedelta(days=30)
    elif plan == Membership.Plan.YEARLY:
        obj.renewed_at = timezone.now() + timedelta(days=365)
    else:
        obj.renewed_at = None
    await obj.asave()
    return obj


async def list_notifications(user):
    return [n async for n in Notification.objects.filter(user=user)]


async def unread_count(user) -> int:
    return await Notification.objects.filter(user=user, read=False).acount()


async def mark_read(user, notif_id: int):
    n = await Notification.objects.filter(user=user, pk=notif_id).afirst()
    if n and not n.read:
        n.read = True
        await n.asave(update_fields=["read"])
    return n


async def mark_all_read(user):
    await Notification.objects.filter(user=user, read=False).aupdate(read=True)


async def get_preferences(user):
    obj, _ = await UserPreferences.objects.aget_or_create(user=user)
    return obj


async def update_preferences(user, data: dict):
    obj, _ = await UserPreferences.objects.aget_or_create(user=user)
    for k, v in data.items():
        setattr(obj, k, v)
    await obj.asave()
    return obj


# ---------------------------------------------------------------------------
# AI wellness assistant
# ---------------------------------------------------------------------------
ASSISTANT_MAX_QUESTION = 1000

_GOAL_LABELS = {
    "energy": "energy", "immunity": "immunity", "sleep": "sleep", "stress": "stress",
    "bone_joint": "bone and joint health", "heart": "heart health",
    "hair_skin_nails": "hair, skin and nails", "muscle": "muscle", "digestion": "digestion",
}

_ASSISTANT_DISCLAIMER = (
    "This is general wellness information, not medical advice. "
    "Speak with a qualified healthcare professional about personal concerns."
)


def _build_assistant_answer(question: str, assessment) -> str:
    q = question.lower()
    goals = []
    answers = {}
    if assessment is not None:
        answers = getattr(assessment, "answers", None) or {}
        for g in answers.get("goals") or []:
            goals.append(_GOAL_LABELS.get(g, str(g).replace("_", " ")))

    parts = []
    if any(word in q for word in ("protein",)):
        parts.append(
            "Protein supports muscle repair and steady energy. Good options include lentils, beans, "
            "paneer, tofu, eggs, fish, dairy and nuts. Spreading intake across meals is usually easier "
            "than concentrating it in one sitting."
        )
    elif any(word in q for word in ("vitamin", "supplement", "b12", "b 12", "iron", "calcium", "zinc", "omega")):
        parts.append(
            "Supplements are most useful when they fill a genuine gap. Nutrient needs depend on your diet, "
            "sun exposure, age and any medical conditions, so review specific products with a qualified "
            "professional rather than starting several at once."
        )
    elif any(word in q for word in ("sleep", "tired", "fatigue", "insomnia")):
        parts.append(
            "Consistent sleep and wake times, a dark and cool room, and reducing late caffeine or screens "
            "often improve sleep quality. Persistent fatigue is worth discussing with a clinician."
        )
    elif any(word in q for word in ("stress", "anxiety", "mood", "relax")):
        parts.append(
            "Gentle daily movement, slow breathing, time outdoors and a regular routine can help with "
            "stress. If stress is persistent or affecting daily life, professional support is worthwhile."
        )
    elif any(word in q for word in ("exercise", "workout", "activity", "steps", "weight", "muscle")):
        parts.append(
            "Aim for activity you can sustain: a mix of walking, light strength work and mobility, "
            "building up gradually. Comfort and consistency matter more than intensity."
        )
    elif any(word in q for word in ("diet", "nutrition", "food", "meal", "eat", "hydration", "water")):
        parts.append(
            "A varied diet with vegetables, fruit, whole grains, a protein source and enough fluids covers "
            "most everyday needs. Small, repeatable changes tend to work better than restrictive plans."
        )
    else:
        parts.append(
            "A helpful starting point is a balanced routine: varied meals, regular movement, consistent "
            "sleep and enough fluids. Tell me which area you want to focus on and I can go deeper."
        )

    if goals:
        parts.append("Since you selected these goals, keep them in focus: " + ", ".join(sorted(set(goals))) + ".")

    sleep = answers.get("sleep_hours")
    if sleep is not None:
        try:
            if float(sleep) < 7:
                parts.append("Your latest assessment reported under 7 hours of sleep; a consistent bedtime routine may help.")
        except (TypeError, ValueError):
            pass

    parts.append(_ASSISTANT_DISCLAIMER)
    return " ".join(parts)


async def answer_assistant_question(user, question: str) -> str:
    from apps.assessments import services as assessment_services

    assessment = await assessment_services.get_latest_assessment(user)
    return _build_assistant_answer(question, assessment)


# ---------------------------------------------------------------------------
# Wellness plan generation
# ---------------------------------------------------------------------------

def _goal_activities(goal_slug: str) -> list[dict]:
    """Return activity templates for a given goal slug."""
    templates = {
        "energy": [
            {"title": "Start the day with a protein-rich breakfast", "description": "Include eggs, Greek yogurt, or lentils to support steady morning energy.", "activity_type": "nutrition"},
            {"title": "Take a 10-minute walk after lunch", "description": "Light movement after meals supports energy levels and digestion.", "activity_type": "activity"},
            {"title": "Maintain consistent sleep and wake times", "description": "A regular sleep schedule helps regulate energy throughout the day.", "activity_type": "sleep"},
        ],
        "immunity": [
            {"title": "Eat a variety of colorful fruits and vegetables", "description": "Different colors provide different antioxidants and phytonutrients.", "activity_type": "nutrition"},
            {"title": "Stay well hydrated", "description": "Adequate fluids support immune function and overall health.", "activity_type": "hydration"},
            {"title": "Get 7-8 hours of sleep", "description": "Consistent, quality sleep supports normal immune-system function.", "activity_type": "sleep"},
        ],
        "sleep": [
            {"title": "Set a consistent bedtime routine", "description": "Go to bed and wake up at the same time each day.", "activity_type": "sleep"},
            {"title": "Reduce screens 30 minutes before bed", "description": "Blue light can interfere with natural sleep signals.", "activity_type": "sleep"},
            {"title": "Keep your bedroom cool and dark", "description": "A comfortable sleep environment supports better rest.", "activity_type": "sleep"},
        ],
        "stress": [
            {"title": "Practice slow breathing for 5 minutes", "description": "Gentle breathing exercises can help manage daily stress.", "activity_type": "stress_management"},
            {"title": "Take a short walk outdoors", "description": "Time outdoors and light movement support stress resilience.", "activity_type": "activity"},
            {"title": "Schedule a regular relaxation break", "description": "Build quiet time into your day for mental reset.", "activity_type": "stress_management"},
        ],
        "bone_joint": [
            {"title": "Include calcium-rich foods daily", "description": "Dairy, fortified plant milks, and leafy greens support bone health.", "activity_type": "nutrition"},
            {"title": "Do gentle joint mobility exercises", "description": "Range-of-movement exercises support joint comfort and flexibility.", "activity_type": "activity"},
            {"title": "Get safe sun exposure", "description": "Short periods of sunlight support natural vitamin D production.", "activity_type": "lifestyle"},
        ],
        "heart": [
            {"title": "Include omega-3 rich foods", "description": "Fatty fish, flaxseed, or walnuts support cardiovascular wellness.", "activity_type": "nutrition"},
            {"title": "Walk briskly for 20-30 minutes", "description": "Regular cardiovascular activity supports heart health.", "activity_type": "activity"},
            {"title": "Choose whole grains over refined", "description": "Soluble fibre from oats, barley, and beans supports cholesterol management.", "activity_type": "nutrition"},
        ],
        "hair_skin_nails": [
            {"title": "Include protein at every meal", "description": "Protein provides building blocks for hair, skin, and nails.", "activity_type": "nutrition"},
            {"title": "Stay hydrated throughout the day", "description": "Adequate fluids support skin health and elasticity.", "activity_type": "hydration"},
        ],
        "muscle": [
            {"title": "Include protein after activity", "description": "Protein within an hour of exercise supports muscle repair.", "activity_type": "nutrition"},
            {"title": "Do light resistance training twice weekly", "description": "Bodyweight or band exercises support muscle maintenance.", "activity_type": "activity"},
        ],
        "digestion": [
            {"title": "Eat fibre-rich foods daily", "description": "Vegetables, fruits, whole grains, and legumes support digestive regularity.", "activity_type": "nutrition"},
            {"title": "Drink water with meals", "description": "Adequate fluids help fibre work effectively.", "activity_type": "hydration"},
        ],
    }
    return templates.get(goal_slug, [])


async def generate_wellness_plan(user, assessment) -> PersonalizedWellnessPlan:
    """Generate or update a personalized wellness plan from the latest assessment."""
    answers = assessment.answers or {}
    goals = answers.get("goals") or []
    conditions = answers.get("conditions") or []
    diet_type = answers.get("diet_type", "")

    # Get nutrient insights from knowledge base
    nutrient_insights = {"conditions": [], "nutrients": [], "safety_notes": []}

    # Match conditions to nutrients
    condition_mappings = [cm async for cm in WellnessConditionMapping.objects.filter(is_active=True).select_related("category").prefetch_related("nutrients")]
    seen_nutrients = set()
    for cm in condition_mappings:
        # Only match when the user actually has this condition (not "None" or "I don't know")
        if cm.slug in conditions:
            category = cm.category
            condition_info = {
                "condition": cm.name,
                "category": category.name if category else "",
                "wellness_positioning": cm.wellness_positioning,
                "safety_caution": cm.safety_caution,
                "nutrients": [
                    {"name": n.name, "wellness_positioning": n.wellness_positioning, "safety_caution": n.safety_caution}
                    for n in cm.nutrients.all()
                ],
            }
            nutrient_insights["conditions"].append(condition_info)
            for n in cm.nutrients.all():
                if n.slug not in seen_nutrients:
                    seen_nutrients.add(n.slug)
                    nutrient_insights["nutrients"].append({
                        "name": n.name,
                        "wellness_positioning": n.wellness_positioning,
                        "safety_caution": n.safety_caution,
                    })
            if cm.safety_caution:
                nutrient_insights["safety_notes"].append(f"{cm.name}: {cm.safety_caution}")

    # Add safety notes for specific conditions
    if "kidney" in conditions:
        nutrient_insights["safety_notes"].append("Kidney health: High caution. Nutrient and mineral restrictions may be necessary. Consult a healthcare professional before starting supplements.")
    if "pregnant" in answers and answers.get("pregnant"):
        nutrient_insights["safety_notes"].append("Pregnancy: Pregnancy products should be formulated under appropriate professional guidance.")
    if "blood_thinners" in answers and answers.get("on_blood_thinners"):
        nutrient_insights["safety_notes"].append("Blood thinners: Review omega-3, vitamin E, and herbal products with a healthcare professional before use.")

    # Build daily activities from goals
    activities = []
    for idx, goal in enumerate(goals):
        goal_activities = _goal_activities(goal)
        for act in goal_activities:
            activities.append({
                "title": act["title"],
                "description": act["description"],
                "goal_association": goal,
                "activity_type": act["activity_type"],
                "order": idx * 10 + len(activities),
            })

    if not activities:
        activities.append({
            "title": "Complete your health assessment to generate personalized activities",
            "description": "Submit the health assessment to receive a tailored wellness plan.",
            "goal_association": "general",
            "activity_type": "general",
            "order": 0,
        })

    # Match products from catalogue — only active products with real stock are recommended.
    product_recommendations = []
    try:
        products = [
            p
            async for p in catalog_services.detail_queryset().filter(is_active=True, stock__gt=0)[:20]
        ]
        goal_terms = []
        for g in goals:
            goal_terms.extend(_goal_terms_for_goal(g))
        seen_product_ids = set()
        for p in products:
            if p.pk in seen_product_ids:
                continue
            name = (getattr(p, "name", "") or "").lower()
            desc = (getattr(p, "short_description", "") or "").lower()
            benefits = " ".join(str(b) for b in (getattr(p, "benefits", None) or [])).lower()
            category = getattr(p, "category", None)
            category_name = (getattr(category, "name", "") or "").lower()
            ingredient_names = " ".join(
                (getattr(pi.ingredient, "name", "") or "") for pi in p.product_ingredients.all()
            ).lower()
            haystack = " " + " ".join([name, desc, benefits, category_name, ingredient_names]) + " "
            matched_terms = [t for t in goal_terms if t in haystack]
            if not matched_terms:
                continue
            seen_product_ids.add(p.pk)
            product_recommendations.append({
                "id": p.pk,
                "slug": getattr(p, "slug", ""),
                "name": getattr(p, "name", ""),
                "price": getattr(p, "price", None),
                "mrp": getattr(p, "mrp", None),
                "stock": getattr(p, "stock", 0),
                "in_stock": True,
                "matched_terms": matched_terms[:3],
                "reason": f"Matches your interest in: {', '.join(matched_terms[:3])}.",
            })
    except Exception:
        product_recommendations = []

    # Create or update plan
    plan, created = await PersonalizedWellnessPlan.objects.aupdate_or_create(
        user=user,
        assessment=assessment,
        defaults={
            "status": PersonalizedWellnessPlan.Status.GENERATED,
            "summary": f"Personalized wellness plan based on your assessment goals: {', '.join(goals) if goals else 'general wellness'}.",
            "recommendations": json_safe({"products": product_recommendations, "goals": goals}),
            "nutrient_insights": json_safe(nutrient_insights),
            "daily_activities": json_safe(activities),
        },
    )

    # Create activity records
    if created:
        for act in activities:
            await WellnessActivity.objects.acreate(
                plan=plan,
                title=act["title"],
                description=act["description"],
                goal_association=act["goal_association"],
                activity_type=act["activity_type"],
                order=act["order"],
            )

    return plan


def _goal_terms_for_goal(goal_slug: str) -> list[str]:
    """Return search terms for matching products to a goal."""
    terms = {
        "energy": ["b12", "b-complex", "iron", "multivitamin", "energy"],
        "immunity": ["vitamin c", "zinc", "immunity", "immune", "vitamin d"],
        "sleep": ["magnesium", "sleep", "melatonin", "calm"],
        "stress": ["ashwagandha", "magnesium", "stress", "calm", "adaptogen"],
        "bone_joint": ["calcium", "vitamin d", "joint", "bone", "collagen", "omega"],
        "heart": ["omega", "fish oil", "heart", "coq10", "magnesium"],
        "hair_skin_nails": ["biotin", "collagen", "hair", "skin", "nail", "zinc"],
        "muscle": ["protein", "creatine", "muscle", "amino", "magnesium"],
        "digestion": ["probiotic", "fiber", "digest", "gut", "enzyme"],
    }
    return terms.get(goal_slug, [])

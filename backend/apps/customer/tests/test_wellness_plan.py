import pytest

pytestmark = pytest.mark.django_db

URL = "/api/v1/wellness-plan/"


def test_requires_auth(api_client):
    assert api_client.get(URL).status_code == 401


def test_no_assessment_returns_404(auth_client, user):
    r = auth_client.get(URL)
    assert r.status_code == 404
    assert r.data["error"]["code"] == "not_found"


def test_plan_generated_from_assessment(auth_client, user):
    """A customer with a completed assessment receives a valid personalized plan."""
    r = auth_client.post("/api/v1/assessments/", {
        "age": 34, "gender": "female", "height_cm": 160, "weight_kg": "58.5", "pregnant": False,
        "work_type": "desk", "sleep_hours": 6, "exercise_days": 2, "stress_level": 4,
        "diet_type": "vegetarian", "goals": ["energy", "immunity"], "conditions": ["none"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })
    assert r.status_code == 201, r.content

    r = auth_client.get(URL)
    assert r.status_code == 200, r.content
    data = r.data

    # Required fields present
    assert "id" in data
    assert data["status"] == "generated"
    assert "summary" in data
    assert "recommendations" in data
    assert "nutrient_insights" in data
    assert "daily_activities" in data
    assert "activities" in data
    assert "activity_completions" in data

    # Assessment reference present
    assert data["assessment"] is not None

    # Activities were created
    assert len(data["activities"]) > 0

    # No completions yet
    assert data["activity_completions"] == []


def test_no_duplicate_plans_on_repeated_calls(auth_client, user):
    """Repeated API calls do not create duplicate plans or activities."""
    auth_client.post("/api/v1/assessments/", {
        "age": 34, "gender": "female", "height_cm": 160, "weight_kg": "58.5", "pregnant": False,
        "work_type": "desk", "sleep_hours": 6, "exercise_days": 2, "stress_level": 4,
        "diet_type": "vegetarian", "goals": ["energy"], "conditions": ["none"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })

    r1 = auth_client.get(URL)
    assert r1.status_code == 200
    plan_id_1 = r1.data["id"]
    activity_count_1 = len(r1.data["activities"])

    r2 = auth_client.get(URL)
    assert r2.status_code == 200
    plan_id_2 = r2.data["id"]
    activity_count_2 = len(r2.data["activities"])

    # Same plan, same activities — no duplicates
    assert plan_id_1 == plan_id_2
    assert activity_count_1 == activity_count_2


def test_customer_isolation(auth_client, api_client, user, db):
    """Different customers cannot access each other's plans."""
    from rest_framework_simplejwt.tokens import RefreshToken
    from apps.accounts.models import User

    # User 1 submits assessment and gets a plan
    auth_client.post("/api/v1/assessments/", {
        "age": 34, "gender": "female", "height_cm": 160, "weight_kg": "58.5", "pregnant": False,
        "work_type": "desk", "sleep_hours": 6, "exercise_days": 2, "stress_level": 4,
        "diet_type": "vegetarian", "goals": ["energy"], "conditions": ["none"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })
    r1 = auth_client.get(URL)
    assert r1.status_code == 200
    plan_id = r1.data["id"]

    # User 2 tries to access the same plan URL
    other = User.objects.create_user("o@example.com", "Str0ng!Passw0rd")
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(other).access_token}")
    r2 = api_client.get(URL)
    # User 2 has no assessment, so gets 404
    assert r2.status_code == 404


def test_plan_includes_nutrient_insights_from_knowledge_base(auth_client, user):
    """Plan includes nutrient insights mapped from the condition-to-nutrient knowledge base."""
    # Submit assessment with a known condition (diabetes -> chromium, magnesium, etc.)
    auth_client.post("/api/v1/assessments/", {
        "age": 45, "gender": "male", "height_cm": 175, "weight_kg": "85.0", "pregnant": False,
        "work_type": "desk", "sleep_hours": 7, "exercise_days": 3, "stress_level": 3,
        "diet_type": "non_veg", "goals": ["heart"], "conditions": ["diabetes"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })

    r = auth_client.get(URL)
    assert r.status_code == 200, r.content
    insights = r.data["nutrient_insights"]

    # Should contain condition mappings from knowledge base
    assert len(insights["conditions"]) > 0
    diabetes_found = any(c["condition"] == "Diabetes / Prediabetes" for c in insights["conditions"])
    assert diabetes_found, "Diabetes condition mapping should be present"

    # Nutrients should include chromium, magnesium, etc.
    nutrient_names = [n["name"] for n in insights["nutrients"]]
    assert "Chromium" in nutrient_names
    assert "Magnesium" in nutrient_names

    # Safety cautions should be preserved
    assert len(insights["safety_notes"]) > 0


def test_plan_response_matches_frontend_structure(auth_client, user):
    """Plan response structure matches what the frontend expects."""
    auth_client.post("/api/v1/assessments/", {
        "age": 34, "gender": "female", "height_cm": 160, "weight_kg": "58.5", "pregnant": False,
        "work_type": "desk", "sleep_hours": 6, "exercise_days": 2, "stress_level": 4,
        "diet_type": "vegetarian", "goals": ["energy", "immunity"], "conditions": ["none"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })

    r = auth_client.get(URL)
    assert r.status_code == 200
    data = r.data

    # Frontend accesses these fields
    assert "recommendations" in data
    assert "goals" in data["recommendations"]
    assert "products" in data["recommendations"]
    assert "nutrient_insights" in data
    assert "conditions" in data["nutrient_insights"]
    assert "nutrients" in data["nutrient_insights"]
    assert "safety_notes" in data["nutrient_insights"]
    assert "daily_activities" in data
    assert "activities" in data
    assert "activity_completions" in data

    # Each activity has expected fields
    if data["activities"]:
        act = data["activities"][0]
        assert "id" in act
        assert "title" in act
        assert "description" in act
        assert "goal_association" in act
        assert "activity_type" in act
        assert "order" in act

    # Each product has expected fields
    for product in data["recommendations"]["products"]:
        assert "id" in product
        assert "name" in product
        assert "price" in product
        assert "in_stock" in product


def test_decimal_price_serialization_in_plan(auth_client, user, catalog):
    """Plan generation with Decimal price/mrp does not raise TypeError."""
    # Submit assessment with goals that match catalogue products
    r = auth_client.post("/api/v1/assessments/", {
        "age": 34, "gender": "female", "height_cm": 160, "weight_kg": "58.5", "pregnant": False,
        "work_type": "desk", "sleep_hours": 6, "exercise_days": 2, "stress_level": 4,
        "diet_type": "vegetarian", "goals": ["immunity"], "conditions": ["none"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })
    assert r.status_code == 201, r.content

    # Plan generation must not fail with TypeError: Object of type Decimal is not JSON serializable
    r = auth_client.get(URL)
    assert r.status_code == 200, r.content
    data = r.data

    # Products with matched terms should be present
    products = data["recommendations"]["products"]
    if products:
        # price and mrp must be JSON numbers, not strings or Decimal objects
        for product in products:
            price = product["price"]
            mrp = product["mrp"]
            if price is not None:
                assert isinstance(price, (int, float)), f"price {price!r} is {type(price).__name__}, not int/float"
            if mrp is not None:
                assert isinstance(mrp, (int, float)), f"mrp {mrp!r} is {type(mrp).__name__}, not int/float"


def test_plan_numeric_types_preserved(auth_client, user, catalog):
    """Whole-number prices become int, fractional prices become float — no strings."""
    r = auth_client.post("/api/v1/assessments/", {
        "age": 34, "gender": "female", "height_cm": 160, "weight_kg": "58.5", "pregnant": False,
        "work_type": "desk", "sleep_hours": 6, "exercise_days": 2, "stress_level": 4,
        "diet_type": "vegetarian", "goals": ["immunity"], "conditions": ["none"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })
    assert r.status_code == 201, r.content

    r = auth_client.get(URL)
    assert r.status_code == 200, r.content
    data = r.data

    products = data["recommendations"]["products"]
    for product in products:
        price = product["price"]
        mrp = product["mrp"]
        # Decimal('200.00') -> int(200); Decimal('600.00') -> int(600)
        if price is not None:
            assert isinstance(price, (int, float))
            # If the original Decimal was a whole number, it should be int
            if isinstance(price, int):
                assert price > 0
        if mrp is not None:
            assert isinstance(mrp, (int, float))
            if isinstance(mrp, int):
                assert mrp > 0


# ---------------------------------------------------------------------------
# Helpers + new coverage: activity completion & product recommendations
# ---------------------------------------------------------------------------

COMPLETE_URL = "/api/v1/wellness/activities/{}/complete/"


def _create_plan(auth_client, goals=None, conditions=None):
    """Submit an assessment and return the generated plan payload."""
    r = auth_client.post("/api/v1/assessments/", {
        "age": 34, "gender": "female", "height_cm": 160, "weight_kg": "58.5", "pregnant": False,
        "work_type": "desk", "sleep_hours": 6, "exercise_days": 2, "stress_level": 4,
        "diet_type": "vegetarian", "goals": goals or ["immunity"], "conditions": conditions or ["none"],
        "takes_medicines": False, "allergies": ["none"], "health_data_consent": True,
        "disclaimer_accepted": True,
    })
    assert r.status_code == 201, r.content
    plan_resp = auth_client.get(URL)
    assert plan_resp.status_code == 200, plan_resp.content
    return plan_resp.data


def test_activity_completion_persists_after_refetch(auth_client, user, catalog):
    """Marking an activity complete is persisted and returned on the next plan fetch."""
    data = _create_plan(auth_client)
    activity_id = data["activities"][0]["id"]

    r = auth_client.post(COMPLETE_URL.format(activity_id), {"completed": True})
    assert r.status_code == 200, r.content
    assert r.data["completed"] is True
    assert r.data["activity"] == activity_id

    refetched = auth_client.get(URL).data
    matches = [c for c in refetched["activity_completions"] if c["activity"] == activity_id]
    assert len(matches) == 1
    assert matches[0]["completed"] is True


def test_activity_completion_no_duplicates_on_repeat(auth_client, user, catalog):
    """Repeated completion calls do not create duplicate completion records."""
    data = _create_plan(auth_client)
    activity_id = data["activities"][0]["id"]

    for _ in range(3):
        r = auth_client.post(COMPLETE_URL.format(activity_id), {"completed": True})
        assert r.status_code == 200, r.content

    refetched = auth_client.get(URL).data
    matches = [c for c in refetched["activity_completions"] if c["activity"] == activity_id]
    assert len(matches) == 1, "duplicate completion records were created"


def test_activity_completion_can_be_undone(auth_client, user, catalog):
    """A completed activity can be marked incomplete again (undo)."""
    data = _create_plan(auth_client)
    activity_id = data["activities"][0]["id"]

    auth_client.post(COMPLETE_URL.format(activity_id), {"completed": True})
    r = auth_client.post(COMPLETE_URL.format(activity_id), {"completed": False})
    assert r.status_code == 200, r.content
    assert r.data["completed"] is False

    refetched = auth_client.get(URL).data
    matches = [c for c in refetched["activity_completions"] if c["activity"] == activity_id]
    assert len(matches) == 1
    assert matches[0]["completed"] is False


def test_activity_completion_progress_reflects_actual(auth_client, user, catalog):
    """Progress (completed count) reflects the persisted completion records."""
    data = _create_plan(auth_client)
    activity_id = data["activities"][0]["id"]

    auth_client.post(COMPLETE_URL.format(activity_id), {"completed": True})
    refetched = auth_client.get(URL).data
    completed = [c for c in refetched["activity_completions"] if c["completed"]]
    assert len(completed) == 1
    assert completed[0]["activity"] == activity_id


def test_activity_completion_isolated_between_customers(auth_client, api_client, user, catalog):
    """One customer cannot complete another customer's activity."""
    data = _create_plan(auth_client)
    activity_id = data["activities"][0]["id"]

    from rest_framework_simplejwt.tokens import RefreshToken
    from apps.accounts.models import User

    other = User.objects.create_user("other@example.com", "Str0ng!Passw0rd")
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {RefreshToken.for_user(other).access_token}")
    r = api_client.post(COMPLETE_URL.format(activity_id), {"completed": True})
    assert r.status_code == 403


def test_recommendations_exclude_out_of_stock(auth_client, user, catalog):
    """Out-of-stock products (Zinc, stock=0) are excluded; in-stock matches remain."""
    data = _create_plan(auth_client, goals=["immunity"])
    products = data["recommendations"]["products"]
    names = [p["name"] for p in products]

    assert "Vitamin D3" in names, "in-stock matched product should be recommended"
    assert "Zinc" not in names, "out-of-stock product must be excluded"
    for p in products:
        assert p["in_stock"] is True
        assert p["stock"] > 0


def test_recommendations_exclude_inactive(auth_client, user, catalog):
    """Inactive products are excluded even when they have stock."""
    from apps.catalog.models import Product

    Product.objects.filter(slug="vitamin-d3").update(is_active=False)
    data = _create_plan(auth_client, goals=["immunity"])
    names = [p["name"] for p in data["recommendations"]["products"]]
    assert "Vitamin D3" not in names


def test_recommendation_price_matches_catalogue(auth_client, user, catalog):
    """Recommended product price matches the real catalogue value."""
    data = _create_plan(auth_client, goals=["immunity"])
    products = {p["name"]: p for p in data["recommendations"]["products"]}
    d3 = catalog["d3"]
    assert "Vitamin D3" in products
    assert products["Vitamin D3"]["price"] == float(d3.price)
    assert products["Vitamin D3"]["mrp"] == float(d3.mrp)


def test_recommendations_empty_state(auth_client, user, catalog):
    """When no in-stock product matches, the product list is empty (graceful empty state)."""
    data = _create_plan(auth_client, goals=["digestion"])
    assert data["recommendations"]["products"] == []


def test_add_to_cart_respects_stock(auth_client, user, catalog):
    """Adding an out-of-stock product to the cart is rejected by inventory validation."""
    zinc = catalog["zinc"]
    r = auth_client.post("/api/v1/cart/items/", {"product_id": zinc.id, "quantity": 1})
    assert r.status_code == 409, r.content


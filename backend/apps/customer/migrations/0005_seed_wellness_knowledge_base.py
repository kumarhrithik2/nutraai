"""Seed the wellness knowledge base with data from the Disease-to-Nutrient Master Map PDF."""
from django.db import migrations


# 11 categories from page 1 of the PDF
CATEGORIES = [
    {"slug": "blood_sugar_metabolic", "name": "Blood sugar / metabolic wellness", "description": "Blood glucose metabolism and metabolic wellness support.", "order": 1},
    {"slug": "heart_cholesterol", "name": "Heart / cholesterol support", "description": "Cardiovascular wellness and cholesterol management support.", "order": 2},
    {"slug": "weight_management", "name": "Weight management", "description": "Satiety and healthy weight-management support.", "order": 3},
    {"slug": "digestive_gut", "name": "Digestive / gut health", "description": "Digestive comfort and gut health support.", "order": 4},
    {"slug": "sleep_stress", "name": "Sleep and stress", "description": "Sleep quality and stress management support.", "order": 5},
    {"slug": "immunity", "name": "Immunity", "description": "Normal immune-system function support.", "order": 6},
    {"slug": "bone_joint", "name": "Bone and joint health", "description": "Bone strength and joint comfort support.", "order": 7},
    {"slug": "womens_health", "name": "Women's health", "description": "Women's wellness across life stages.", "order": 8},
    {"slug": "mens_health", "name": "Men's health", "description": "Men's wellness across life stages.", "order": 9},
    {"slug": "hair_skin_beauty", "name": "Hair / skin / beauty", "description": "Hair, skin, and nail wellness support.", "order": 10},
    {"slug": "senior_nutrition", "name": "Senior nutrition", "description": "Aging wellness and senior nutritional support.", "order": 11},
]

# Nutrient references from the PDF
NUTRIENTS = [
    {"slug": "soluble_fibre", "name": "Soluble fibre", "description": "Dietary fibre that dissolves in water, supporting digestive and metabolic health.", "wellness_positioning": "Supports blood glucose metabolism, cholesterol management, and digestive health.", "safety_caution": "Increase fibre gradually and maintain adequate fluid intake.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "chromium", "name": "Chromium", "description": "Trace mineral involved in carbohydrate and lipid metabolism.", "wellness_positioning": "Supports blood glucose metabolism and healthy weight management.", "safety_caution": "Use with caution if taking diabetes medications; monitor blood glucose.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "magnesium", "name": "Magnesium", "description": "Essential mineral involved in hundreds of enzymatic reactions.", "wellness_positioning": "Supports blood glucose metabolism, blood pressure, sleep, stress, bone health, and muscle function.", "safety_caution": "High doses may cause digestive upset. Consider kidney function before supplementation.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "alpha_lipoic_acid", "name": "Alpha-lipoic acid", "description": "Antioxidant compound involved in energy metabolism.", "wellness_positioning": "Supports blood glucose metabolism and antioxidant defense.", "safety_caution": "Only after regulatory review. May interact with diabetes medications.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "vitamin_d", "name": "Vitamin D", "description": "Fat-soluble vitamin important for calcium absorption and immune function.", "wellness_positioning": "Supports bone health, immune function, and mood when deficient.", "safety_caution": "Appropriate dosage is important. Excessive vitamin D can cause toxicity.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "protein", "name": "Protein", "description": "Essential macronutrient for tissue building and repair.", "wellness_positioning": "Supports satiety, weight management, blood glucose metabolism, and muscle health.", "safety_caution": "Protein requirements vary with kidney function and individual health status.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "cinnamon", "name": "Cinnamon", "description": "Spice with potential effects on glucose metabolism.", "wellness_positioning": "Traditional use for blood glucose support.", "safety_caution": "Only after regulatory review. Not a substitute for diabetes medication.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "berberine", "name": "Berberine", "description": "Plant compound with metabolic effects.", "wellness_positioning": "Traditional use for blood glucose and cholesterol support.", "safety_caution": "Only after regulatory review. May interact with medications.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "psyllium", "name": "Psyllium", "description": "Soluble fibre supplement from Plantago ovata seeds.", "wellness_positioning": "Supports satiety, weight management, and digestive regularity.", "safety_caution": "Increase fibre gradually and maintain adequate fluid intake.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "green_tea_extract", "name": "Green tea extract", "description": "Concentrated extract from Camellia sinensis leaves.", "wellness_positioning": "Supports healthy weight management and antioxidant defense.", "safety_caution": "Contains caffeine. May not be suitable for everyone.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "probiotics", "name": "Probiotics", "description": "Live beneficial microorganisms for gut health.", "wellness_positioning": "Supports digestive health, immune function, and weight management.", "safety_caution": "IBS varies considerably; some strains may worsen symptoms in sensitive individuals.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "l_carnitine", "name": "L-carnitine", "description": "Amino acid derivative involved in fatty acid metabolism.", "wellness_positioning": "Supports energy metabolism and weight management.", "safety_caution": "Consult a healthcare professional before use.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "potassium", "name": "Potassium", "description": "Essential mineral and electrolyte for fluid balance and blood pressure.", "wellness_positioning": "Supports blood pressure management and cardiovascular health.", "safety_caution": "Potassium may be unsuitable in certain kidney conditions or with certain medications.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "omega_3", "name": "Omega-3", "description": "Essential fatty acids (EPA/DHA) for heart and brain health.", "wellness_positioning": "Supports cardiovascular wellness, triglyceride management, and inflammation balance.", "safety_caution": "Plant sterols and omega-3 require appropriate formulation and claim substantiation. May interact with blood thinners.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "beetroot", "name": "Beetroot / nitrate", "description": "Root vegetable rich in dietary nitrates.", "wellness_positioning": "Supports blood pressure management and cardiovascular health.", "safety_caution": "Use as part of a balanced diet.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "plant_sterols", "name": "Plant sterols", "description": "Plant compounds that may help manage cholesterol.", "wellness_positioning": "Supports healthy cholesterol levels.", "safety_caution": "Plant sterols require appropriate formulation and claim substantiation.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "flaxseed", "name": "Flaxseed", "description": "Seed rich in omega-3 and fibre.", "wellness_positioning": "Supports healthy cholesterol levels and digestive health.", "safety_caution": "Use as part of a balanced diet.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "niacin", "name": "Niacin (Vitamin B3)", "description": "B vitamin involved in energy metabolism.", "wellness_positioning": "Supports healthy cholesterol levels.", "safety_caution": "Only under professional supervision. High doses can cause flushing and liver effects.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "coq10", "name": "CoQ10", "description": "Coenzyme involved in cellular energy production.", "wellness_positioning": "Supports cardiovascular wellness and cellular energy.", "safety_caution": "May interact with blood thinners and blood pressure medications.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "folate", "name": "Folate (Vitamin B9)", "description": "B vitamin important for cell division and fetal development.", "wellness_positioning": "Supports cardiovascular wellness, pregnancy, and energy metabolism.", "safety_caution": "Persistently low levels require medical evaluation.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "antioxidants", "name": "Antioxidants", "description": "Compounds that protect cells from oxidative stress.", "wellness_positioning": "Supports cardiovascular wellness and cellular health.", "safety_caution": "Obtain primarily from a varied diet.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "choline", "name": "Choline", "description": "Essential nutrient for liver and brain health.", "wellness_positioning": "Supports liver wellness and fat metabolism.", "safety_caution": "Never claim that supplements reverse fatty liver. Medical evaluation may be needed.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "vitamin_e", "name": "Vitamin E", "description": "Fat-soluble antioxidant vitamin.", "wellness_positioning": "Supports liver wellness and cellular protection.", "safety_caution": "Use as part of a balanced diet.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "iron", "name": "Iron", "description": "Essential mineral for oxygen transport and energy.", "wellness_positioning": "Supports iron deficiency, anemia, menstrual wellness, and energy metabolism.", "safety_caution": "Excess iron can be harmful. Deficiency should ideally be confirmed. Heavy menstrual bleeding may require medical assessment.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "folic_acid", "name": "Folic acid", "description": "Synthetic form of folate important in pregnancy.", "wellness_positioning": "Supports pregnancy nutrition and fetal neural development.", "safety_caution": "Pregnancy products should be formulated under appropriate professional guidance.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "iodine", "name": "Iodine", "description": "Essential mineral for thyroid hormone production.", "wellness_positioning": "Supports thyroid wellness and pregnancy nutrition.", "safety_caution": "Excess iodine may be harmful. Thyroid disorders need medical care.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "calcium", "name": "Calcium", "description": "Essential mineral for bone health.", "wellness_positioning": "Supports bone health, osteoporosis prevention, and pregnancy nutrition.", "safety_caution": "Do not position supplements as osteoporosis treatment.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "dha", "name": "DHA", "description": "Omega-3 fatty acid important for brain and eye development.", "wellness_positioning": "Supports pregnancy nutrition and brain health.", "safety_caution": "Pregnancy products should be formulated under appropriate professional guidance.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "selenium", "name": "Selenium", "description": "Trace mineral with antioxidant functions.", "wellness_positioning": "Supports thyroid wellness and immune function.", "safety_caution": "Excess iodine and selenium may be harmful.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "zinc", "name": "Zinc", "description": "Essential mineral for immune function and wound healing.", "wellness_positioning": "Supports immune function, thyroid wellness, and wound healing.", "safety_caution": "Excess zinc can interfere with copper absorption.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "melatonin", "name": "Melatonin", "description": "Hormone that regulates sleep-wake cycles.", "wellness_positioning": "Supports sleep difficulty where legally/appropriately applicable.", "safety_caution": "Consider age, medications and safety. Avoid disease-treatment claims.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "vitamin_b12", "name": "Vitamin B12", "description": "B vitamin important for nerve function and blood formation.", "wellness_positioning": "Supports energy metabolism, nervous-system nutrition, and B12 deficiency risk.", "safety_caution": "Persistent deficiency requires medical evaluation.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "vitamin_b6", "name": "Vitamin B6", "description": "B vitamin involved in amino acid metabolism.", "wellness_positioning": "Supports energy metabolism, B12 deficiency risk, and menstrual wellness.", "safety_caution": "Use as part of a balanced diet.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "vitamin_k", "name": "Vitamin K", "description": "Vitamin important for blood clotting and bone health.", "wellness_positioning": "Supports bone health and osteoporosis risk.", "safety_caution": "Do not position supplements as osteoporosis treatment.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "glucosamine", "name": "Glucosamine", "description": "Compound found in cartilage.", "wellness_positioning": "Supports joint health and osteoarthritis comfort.", "safety_caution": "Evidence varies by ingredient. Check medication interactions.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "chondroitin", "name": "Chondroitin", "description": "Compound found in cartilage.", "wellness_positioning": "Supports joint health and osteoarthritis comfort.", "safety_caution": "Evidence varies by ingredient. Check medication interactions.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "collagen_peptides", "name": "Collagen peptides", "description": "Hydrolyzed collagen protein.", "wellness_positioning": "Supports joint health, osteoarthritis mobility, and skin health.", "safety_caution": "Avoid duplicating the joint-wellness mapping unnecessarily.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "curcumin", "name": "Curcumin", "description": "Active compound in turmeric.", "wellness_positioning": "Supports joint comfort and antioxidant defense.", "safety_caution": "Check medication interactions.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "vitamin_c", "name": "Vitamin C", "description": "Water-soluble antioxidant vitamin.", "wellness_positioning": "Supports immune function, collagen formation, and antioxidant defense.", "safety_caution": "Avoid prevention, infection-treatment and disease-cure claims.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "prebiotics", "name": "Prebiotics", "description": "Dietary fibres that feed beneficial gut bacteria.", "wellness_positioning": "Supports digestive health and constipation relief.", "safety_caution": "Increase fibre gradually and maintain adequate fluid intake.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "peppermint", "name": "Peppermint", "description": "Botanical with traditional digestive uses.", "wellness_positioning": "Supports IBS-type digestive symptoms.", "safety_caution": "IBS varies considerably. Some fibres/FODMAP ingredients may worsen symptoms.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "electrolytes", "name": "Electrolytes", "description": "Minerals that maintain fluid balance.", "wellness_positioning": "Supports hydration and gut recovery.", "safety_caution": "Persistent or severe diarrhea requires medical attention.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "inositol", "name": "Inositol", "description": "Compound involved in cell signaling.", "wellness_positioning": "Supports PCOS-related wellness.", "safety_caution": "Do not claim to cure or treat PCOS.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "leucine", "name": "Leucine", "description": "Essential amino acid for muscle protein synthesis.", "wellness_positioning": "Supports sarcopenia and muscle health.", "safety_caution": "Protein requirements vary with kidney function and individual health status.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "essential_amino_acids", "name": "Essential amino acids", "description": "Amino acids the body cannot synthesize.", "wellness_positioning": "Supports muscle health, sarcopenia, and sports recovery.", "safety_caution": "Product formulation must reflect activity level and intended population.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "carbohydrates", "name": "Carbohydrates", "description": "Macronutrient for energy.", "wellness_positioning": "Supports sports recovery and undernutrition.", "safety_caution": "Product formulation must reflect activity level and intended population.", "source": "Disease-to-Nutrient Master Map PDF"},
    {"slug": "multivitamins_minerals", "name": "Multivitamins/minerals", "description": "Combined vitamin and mineral supplement.", "wellness_positioning": "Supports undernutrition and aging wellness.", "safety_caution": "Underlying causes should be assessed rather than simply treated with supplements.", "source": "Disease-to-Nutrient Master Map PDF"},
]


def seed_knowledge_base(apps, schema_editor):
    WellnessCategory = apps.get_model("customer", "WellnessCategory")
    NutrientReference = apps.get_model("customer", "NutrientReference")
    WellnessConditionMapping = apps.get_model("customer", "WellnessConditionMapping")

    # Create categories
    category_objs = {}
    for cat in CATEGORIES:
        obj, _ = WellnessCategory.objects.update_or_create(
            slug=cat["slug"],
            defaults={"name": cat["name"], "description": cat["description"], "order": cat["order"]},
        )
        category_objs[cat["slug"]] = obj

    # Create nutrients
    nutrient_objs = {}
    for nut in NUTRIENTS:
        obj, _ = NutrientReference.objects.update_or_create(
            slug=nut["slug"],
            defaults={
                "name": nut["name"],
                "description": nut["description"],
                "wellness_positioning": nut["wellness_positioning"],
                "safety_caution": nut["safety_caution"],
                "source": nut["source"],
            },
        )
        nutrient_objs[nut["slug"]] = obj

    # Condition-to-nutrient mappings from the PDF
    # (category_slug, condition_slug, condition_name, description, wellness_positioning, safety_caution, [nutrient_slugs], source_page)
    MAPPINGS = [
        # Blood sugar / metabolic wellness
        ("blood_sugar_metabolic", "diabetes", "Diabetes / Prediabetes", "Blood glucose metabolism concerns.", "Blood glucose metabolism / metabolic wellness support.", "Not a substitute for diabetes medication. Avoid disease-treatment claims.", ["soluble_fibre", "chromium", "magnesium", "alpha_lipoic_acid", "vitamin_d", "protein", "cinnamon", "berberine"], 1),
        # Heart / cholesterol support
        ("heart_cholesterol", "hypertension", "Hypertension", "High blood pressure concerns.", "Cardiovascular wellness and blood pressure support.", "Potassium may be unsuitable in certain kidney conditions or with certain medications.", ["potassium", "magnesium", "dietary_fibre", "omega_3", "beetroot"], 2),
        ("heart_cholesterol", "high_cholesterol", "High Cholesterol / Dyslipidemia", "Elevated cholesterol concerns.", "Cardiovascular wellness and cholesterol management support.", "Plant sterols and omega-3 require appropriate formulation and claim substantiation.", ["soluble_fibre", "plant_sterols", "omega_3", "flaxseed", "niacin"], 3),
        ("heart_cholesterol", "cardiovascular_wellness", "Cardiovascular Wellness", "General cardiovascular health concerns.", "Cardiovascular wellness support.", "Do not claim prevention or treatment of heart disease without permitted claims.", ["omega_3", "coq10", "magnesium", "folate", "antioxidants", "vitamin_d"], 4),
        # Weight management
        ("weight_management", "obesity", "Obesity / Weight Management", "Weight management concerns.", "Satiety and healthy weight-management support.", "Avoid rapid fat-loss and obesity-treatment claims.", ["protein", "soluble_fibre", "psyllium", "green_tea_extract", "chromium", "probiotics", "l_carnitine"], 5),
        # Digestive / gut health
        ("digestive_gut", "fatty_liver", "Fatty Liver / Liver Wellness", "Liver health concerns.", "Liver wellness and fat metabolism support.", "Never claim that supplements reverse fatty liver. Medical evaluation may be needed.", ["choline", "antioxidants", "vitamin_e", "omega_3", "protein", "soluble_fibre"], 6),
        ("digestive_gut", "anemia", "Anemia / Iron Deficiency", "Iron deficiency concerns.", "Iron status and energy metabolism support.", "Excess iron can be harmful. Deficiency should ideally be confirmed.", ["iron", "folate", "vitamin_b12", "vitamin_c", "protein"], 7),
        ("digestive_gut", "b12_deficiency", "Vitamin B12 Deficiency Risk", "B12 deficiency concerns.", "Normal energy metabolism and nervous-system nutrition.", "Persistent deficiency requires medical evaluation.", ["vitamin_b12", "folate", "vitamin_b6", "protein"], 8),
        ("digestive_gut", "vitamin_d_deficiency", "Vitamin D Deficiency", "Vitamin D deficiency concerns.", "Bone health and immune function support when deficient.", "Appropriate dosage is important. Excessive vitamin D can cause toxicity.", ["vitamin_d", "calcium", "magnesium"], 9),
        ("digestive_gut", "constipation", "Constipation", "Digestive regularity concerns.", "Digestive regularity support.", "Increase fibre gradually and maintain adequate fluid intake.", ["psyllium", "soluble_fibre", "prebiotics", "magnesium"], 10),
        ("digestive_gut", "ibs", "IBS-Type Digestive Symptoms", "Irritable bowel-type symptoms.", "Digestive comfort support.", "IBS varies considerably. Some fibres/FODMAP ingredients may worsen symptoms.", ["soluble_fibre", "probiotics", "peppermint"], 11),
        ("digestive_gut", "gerd", "GERD / Reflux", "Reflux concerns.", "Digestive comfort support.", "Avoid ingredients that may aggravate reflux. Not a treatment for GERD.", ["soluble_fibre"], 12),
        ("digestive_gut", "diarrhea", "Diarrhea Risk / Gut Recovery", "Diarrhea and gut recovery concerns.", "Gut recovery and hydration support.", "Persistent or severe diarrhea requires medical attention.", ["probiotics", "electrolytes", "zinc"], 13),
        # Bone and joint health
        ("bone_joint", "osteoporosis", "Osteoporosis Risk", "Bone density concerns.", "Bone strength support.", "Do not position supplements as osteoporosis treatment.", ["calcium", "vitamin_d", "vitamin_k", "magnesium", "protein"], 14),
        ("bone_joint", "osteoarthritis", "Osteoarthritis / Joint Discomfort", "Joint comfort concerns.", "Joint comfort and mobility support.", "Evidence varies by ingredient. Check medication interactions.", ["glucosamine", "chondroitin", "collagen_peptides", "vitamin_c", "curcumin", "protein", "vitamin_d"], 15),
        ("bone_joint", "gout", "Gout", "Gout concerns.", "Gout management support.", "Supplements must not replace prescribed urate-lowering therapy.", ["vitamin_c"], 16),
        # Women's health
        ("womens_health", "pcos", "PCOS-Related Wellness", "PCOS concerns.", "PCOS-related wellness support.", "Do not claim to cure or treat PCOS.", ["inositol", "vitamin_d", "magnesium", "omega_3", "folate"], 17),
        ("womens_health", "menstrual", "Menstrual Wellness", "Menstrual health concerns.", "Menstrual wellness support.", "Heavy menstrual bleeding may require medical assessment.", ["iron", "folate", "magnesium", "vitamin_b6", "omega_3"], 18),
        ("womens_health", "pregnancy", "Pregnancy Nutrition", "Pregnancy nutrition concerns.", "Pregnancy nutrition support.", "Pregnancy products should be formulated under appropriate professional guidance.", ["folic_acid", "iron", "iodine", "vitamin_d", "calcium", "dha"], 19),
        # Men's health / Senior nutrition
        ("mens_health", "thyroid", "Thyroid Wellness", "Thyroid health concerns.", "Thyroid wellness support.", "Excess iodine and selenium may be harmful. Thyroid disorders need medical care.", ["iodine", "selenium", "zinc", "iron", "vitamin_d"], 20),
        ("mens_health", "kidney", "Kidney Health", "Kidney health concerns.", "Kidney wellness support.", "High caution. Nutrient and mineral restrictions may be necessary in kidney disease.", ["protein", "b_complex", "vitamin_d"], 21),
        # Sleep and stress
        ("sleep_stress", "sleep_difficulty", "Sleep Difficulty", "Sleep quality concerns.", "Sleep quality support.", "Consider age, medications and safety. Avoid disease-treatment claims.", ["magnesium", "melatonin"], 22),
        ("sleep_stress", "stress", "Stress / Mental Fatigue", "Stress and mental fatigue concerns.", "Stress management support.", "Avoid claims to treat anxiety, depression or other mental disorders.", ["magnesium", "b_complex", "omega_3"], 23),
        # Immunity
        ("immunity", "immunity", "Immunity", "Immune health concerns.", "Normal immune-system function support.", "Avoid prevention, infection-treatment and disease-cure claims.", ["vitamin_c", "vitamin_d", "zinc", "selenium", "probiotics"], 24),
        ("immunity", "respiratory", "Recurrent Respiratory Symptoms", "Recurrent respiratory symptom concerns.", "Respiratory wellness support.", "Supplements cannot replace diagnosis or treatment of recurrent symptoms.", ["vitamin_c", "vitamin_d", "zinc", "probiotics"], 25),
        # Bone and joint health (additional)
        ("bone_joint", "osteoarthritis_mobility", "Osteoarthritis / Mobility", "Joint mobility concerns.", "Joint mobility support.", "Avoid duplicating the joint-wellness mapping unnecessarily.", ["collagen_peptides", "glucosamine", "chondroitin", "curcumin", "vitamin_c"], 26),
        # Senior nutrition
        ("senior_nutrition", "sarcopenia", "Sarcopenia / Muscle Loss", "Muscle loss concerns.", "Muscle health and strength support.", "Protein requirements vary with kidney function and individual health status.", ["protein", "leucine", "essential_amino_acids", "vitamin_d", "vitamin_b12"], 27),
        ("senior_nutrition", "sports_recovery", "Sports Recovery", "Exercise recovery concerns.", "Exercise recovery support.", "Product formulation must reflect activity level and intended population.", ["protein", "essential_amino_acids", "electrolytes", "carbohydrates", "magnesium"], 28),
        ("senior_nutrition", "poor_appetite", "Poor Appetite / Undernutrition", "Undernutrition concerns.", "Nutritional status support.", "Underlying causes should be assessed rather than simply treated with supplements.", ["protein", "calories", "multivitamins_minerals", "vitamin_b12", "zinc"], 29),
        ("senior_nutrition", "aging", "Aging Wellness", "Aging wellness concerns.", "Aging wellness support.", "Consider medication interactions and age-related nutrient requirements.", ["protein", "vitamin_d", "calcium", "vitamin_b12", "omega_3", "soluble_fibre", "antioxidants"], 30),
        ("senior_nutrition", "migraine", "Migraine Support", "Migraine concerns.", "Migraine management support.", "Not a replacement for migraine diagnosis or treatment.", ["magnesium", "riboflavin", "coq10"], 31),
    ]

    for (cat_slug, cond_slug, cond_name, desc, positioning, caution, nutrient_slugs, page) in MAPPINGS:
        category = category_objs.get(cat_slug)
        if not category:
            continue
        mapping, _ = WellnessConditionMapping.objects.update_or_create(
            slug=cond_slug,
            defaults={
                "category": category,
                "name": cond_name,
                "description": desc,
                "wellness_positioning": positioning,
                "safety_caution": caution,
                "source_page": page,
            },
        )
        mapping.nutrients.set([nutrient_objs[s] for s in nutrient_slugs if s in nutrient_objs])


def unseed_knowledge_base(apps, schema_editor):
    WellnessConditionMapping = apps.get_model("customer", "WellnessConditionMapping")
    NutrientReference = apps.get_model("customer", "NutrientReference")
    WellnessCategory = apps.get_model("customer", "WellnessCategory")
    WellnessConditionMapping.objects.all().delete()
    NutrientReference.objects.all().delete()
    WellnessCategory.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("customer", "0004_wellness_knowledge_base"),
    ]

    operations = [
        migrations.RunPython(seed_knowledge_base, unseed_knowledge_base),
    ]

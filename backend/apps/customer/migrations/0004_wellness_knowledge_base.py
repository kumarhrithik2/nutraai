from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("assessments", "__first__"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("customer", "0003_remove_progress_tracking"),
    ]

    operations = [
        migrations.CreateModel(
            name="WellnessCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=40, unique=True)),
                ("name", models.CharField(max_length=100)),
                ("description", models.TextField(blank=True)),
                ("order", models.PositiveIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"ordering": ["order", "name"]},
        ),
        migrations.CreateModel(
            name="NutrientReference",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=40, unique=True)),
                ("name", models.CharField(max_length=100)),
                ("description", models.TextField(blank=True)),
                ("wellness_positioning", models.TextField(blank=True)),
                ("safety_caution", models.TextField(blank=True)),
                ("source", models.CharField(default="Disease-to-Nutrient Master Map PDF", max_length=100)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="WellnessConditionMapping",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=60, unique=True)),
                ("name", models.CharField(max_length=120)),
                ("description", models.TextField(blank=True)),
                ("wellness_positioning", models.TextField(blank=True)),
                ("safety_caution", models.TextField(blank=True)),
                ("source_page", models.PositiveIntegerField(blank=True, null=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="condition_mappings", to="customer.wellnesscategory")),
                ("nutrients", models.ManyToManyField(blank=True, related_name="condition_mappings", to="customer.nutrientreference")),
            ],
            options={"ordering": ["category__order", "name"]},
        ),
        migrations.CreateModel(
            name="PersonalizedWellnessPlan",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("pending", "Pending"), ("generated", "Generated"), ("failed", "Failed")], default="pending", max_length=16)),
                ("summary", models.TextField(blank=True)),
                ("recommendations", models.JSONField(default=dict)),
                ("nutrient_insights", models.JSONField(default=dict)),
                ("daily_activities", models.JSONField(default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("assessment", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="wellness_plans", to="assessments.assessment")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="wellness_plans", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at", "-id"]},
        ),
        migrations.CreateModel(
            name="WellnessActivity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160)),
                ("description", models.TextField(blank=True)),
                ("goal_association", models.CharField(blank=True, max_length=120)),
                ("activity_type", models.CharField(blank=True, max_length=40)),
                ("order", models.PositiveIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("plan", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="activities", to="customer.personalizedwellnessplan")),
            ],
            options={"ordering": ["order", "created_at"]},
        ),
        migrations.CreateModel(
            name="WellnessActivityCompletion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField(db_index=True)),
                ("completed", models.BooleanField(default=False)),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("activity", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="completions", to="customer.wellnessactivity")),
                ("plan", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="activity_completions", to="customer.personalizedwellnessplan")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="activity_completions", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-date", "-created_at"], "unique_together": {("user", "activity", "date")}},
        ),
        migrations.CreateModel(
            name="WeeklyWellnessReport",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("week_start", models.DateField(db_index=True)),
                ("week_end", models.DateField(db_index=True)),
                ("activities_completed", models.PositiveIntegerField(default=0)),
                ("activities_total", models.PositiveIntegerField(default=0)),
                ("consistency_percentage", models.DecimalField(decimal_places=2, default=0, max_digits=5)),
                ("summary", models.TextField(blank=True)),
                ("strengths", models.JSONField(default=list)),
                ("areas_to_watch", models.JSONField(default=list)),
                ("next_week_suggestions", models.JSONField(default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="weekly_reports", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-week_start"], "unique_together": {("user", "week_start")}},
        ),
    ]

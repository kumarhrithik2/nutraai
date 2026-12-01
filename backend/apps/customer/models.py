from django.conf import settings
from django.db import models


class Membership(models.Model):
    class Plan(models.TextChoices):
        FREE = "free", "Free"
        MONTHLY = "monthly", "Monthly"
        YEARLY = "yearly", "Yearly"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="membership")
    plan = models.CharField(max_length=16, choices=Plan.choices, default=Plan.FREE)
    status = models.CharField(max_length=32, default="active")
    renewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user_id}:{self.plan}"


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=160)
    body = models.TextField(blank=True)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]


class UserPreferences(models.Model):
    LANGUAGE_CHOICES = [("en", "English")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="preferences")
    language = models.CharField(max_length=8, choices=LANGUAGE_CHOICES, default="en")
    email_updates = models.BooleanField(default=False)
    in_app_notifications = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)


# ---------------------------------------------------------------------------
# Wellness Knowledge Base (from Disease-to-Nutrient Master Map PDF)
# ---------------------------------------------------------------------------

class WellnessCategory(models.Model):
    """11 disease-to-nutrient categories from the reference PDF."""

    slug = models.SlugField(max_length=40, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class NutrientReference(models.Model):
    """Structured nutrient knowledge entry from the reference PDF."""

    slug = models.SlugField(max_length=40, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    wellness_positioning = models.TextField(blank=True, help_text="How this nutrient is positioned for wellness (not a treatment claim).")
    safety_caution = models.TextField(blank=True, help_text="Safety caution from the reference PDF.")
    source = models.CharField(max_length=100, default="Disease-to-Nutrient Master Map PDF")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class WellnessConditionMapping(models.Model):
    """Maps a health condition to relevant nutrients with wellness positioning and cautions."""

    slug = models.SlugField(max_length=60, unique=True)
    category = models.ForeignKey(WellnessCategory, on_delete=models.CASCADE, related_name="condition_mappings")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    wellness_positioning = models.TextField(blank=True)
    safety_caution = models.TextField(blank=True)
    nutrients = models.ManyToManyField(NutrientReference, related_name="condition_mappings", blank=True)
    source_page = models.PositiveIntegerField(null=True, blank=True, help_text="Reference PDF page number.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category__order", "name"]

    def __str__(self):
        return self.name


# ---------------------------------------------------------------------------
# Personalized Wellness Plan
# ---------------------------------------------------------------------------

class PersonalizedWellnessPlan(models.Model):
    """A user's personalized wellness plan generated from their assessment."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        GENERATED = "generated", "Generated"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wellness_plans")
    assessment = models.ForeignKey("assessments.Assessment", on_delete=models.CASCADE, related_name="wellness_plans", null=True, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    summary = models.TextField(blank=True)
    recommendations = models.JSONField(default=dict, help_text="Structured AI recommendations.")
    nutrient_insights = models.JSONField(default=dict, help_text="Nutrient intelligence from knowledge base.")
    daily_activities = models.JSONField(default=list, help_text="Generated daily wellness activities.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Wellness plan {self.pk} for user {self.user_id}"


class WellnessActivity(models.Model):
    """A daily wellness activity definition tied to a plan."""

    plan = models.ForeignKey(PersonalizedWellnessPlan, on_delete=models.CASCADE, related_name="activities")
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    goal_association = models.CharField(max_length=120, blank=True)
    activity_type = models.CharField(max_length=40, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "created_at"]

    def __str__(self):
        return self.title


class WellnessActivityCompletion(models.Model):
    """Tracks a user's completion of a wellness activity on a specific date."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activity_completions")
    activity = models.ForeignKey(WellnessActivity, on_delete=models.CASCADE, related_name="completions")
    plan = models.ForeignKey(PersonalizedWellnessPlan, on_delete=models.CASCADE, related_name="activity_completions")
    date = models.DateField(db_index=True)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("user", "activity", "date")]
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.activity.title} on {self.date} ({'completed' if self.completed else 'pending'})"


# ---------------------------------------------------------------------------
# Weekly Wellness Report
# ---------------------------------------------------------------------------

class WeeklyWellnessReport(models.Model):
    """A weekly wellness summary generated from user activity."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="weekly_reports")
    week_start = models.DateField(db_index=True)
    week_end = models.DateField(db_index=True)
    activities_completed = models.PositiveIntegerField(default=0)
    activities_total = models.PositiveIntegerField(default=0)
    consistency_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    summary = models.TextField(blank=True)
    strengths = models.JSONField(default=list)
    areas_to_watch = models.JSONField(default=list)
    next_week_suggestions = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("user", "week_start")]
        ordering = ["-week_start"]

    def __str__(self):
        return f"Weekly report {self.week_start} for user {self.user_id}"

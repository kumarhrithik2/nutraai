from rest_framework import serializers

from .models import (
    Membership,
    Notification,
    UserPreferences,
    WellnessCategory,
    NutrientReference,
    WellnessConditionMapping,
    PersonalizedWellnessPlan,
    WellnessActivity,
    WellnessActivityCompletion,
    WeeklyWellnessReport,
)


class MembershipSerializer(serializers.ModelSerializer):
    renewedAt = serializers.DateTimeField(source="renewed_at", allow_null=True)

    class Meta:
        model = Membership
        fields = ["plan", "status", "renewedAt"]


class SelectPlanSerializer(serializers.Serializer):
    plan = serializers.ChoiceField(choices=["free", "monthly", "yearly"])


class NotificationSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField()

    class Meta:
        model = Notification
        fields = ["id", "title", "body", "read", "created_at"]


class PreferencesSerializer(serializers.ModelSerializer):
    language = serializers.ChoiceField(choices=[code for code, _ in UserPreferences.LANGUAGE_CHOICES])
    email_updates = serializers.BooleanField()
    in_app_notifications = serializers.BooleanField()

    class Meta:
        model = UserPreferences
        fields = ["language", "email_updates", "in_app_notifications"]


# ---------------------------------------------------------------------------
# Wellness Knowledge Base Serializers
# ---------------------------------------------------------------------------

class NutrientReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NutrientReference
        fields = ["slug", "name", "description", "wellness_positioning", "safety_caution", "source", "is_active"]


class WellnessConditionMappingSerializer(serializers.ModelSerializer):
    nutrients = NutrientReferenceSerializer(many=True, read_only=True)

    class Meta:
        model = WellnessConditionMapping
        fields = [
            "slug",
            "category",
            "name",
            "description",
            "wellness_positioning",
            "safety_caution",
            "nutrients",
            "source_page",
            "is_active",
        ]


class WellnessCategorySerializer(serializers.ModelSerializer):
    condition_mappings = WellnessConditionMappingSerializer(many=True, read_only=True)

    class Meta:
        model = WellnessCategory
        fields = ["slug", "name", "description", "order", "is_active", "condition_mappings"]


# ---------------------------------------------------------------------------
# Personalized Wellness Plan Serializers
# ---------------------------------------------------------------------------

class WellnessActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = WellnessActivity
        fields = ["id", "title", "description", "goal_association", "activity_type", "order", "is_active"]


class WellnessActivityCompletionSerializer(serializers.ModelSerializer):
    activity_title = serializers.CharField(source="activity.title", read_only=True)
    activity_goal = serializers.CharField(source="activity.goal_association", read_only=True)

    class Meta:
        model = WellnessActivityCompletion
        fields = ["id", "activity", "activity_title", "activity_goal", "plan", "date", "completed", "completed_at", "created_at", "updated_at"]


class WellnessActivityCompletionUpdateSerializer(serializers.Serializer):
    completed = serializers.BooleanField()


class PersonalizedWellnessPlanSerializer(serializers.ModelSerializer):
    activities = WellnessActivitySerializer(many=True, read_only=True)
    activity_completions = WellnessActivityCompletionSerializer(many=True, read_only=True)

    class Meta:
        model = PersonalizedWellnessPlan
        fields = [
            "id",
            "assessment",
            "status",
            "summary",
            "recommendations",
            "nutrient_insights",
            "daily_activities",
            "activities",
            "activity_completions",
            "created_at",
            "updated_at",
        ]


# ---------------------------------------------------------------------------
# Weekly Wellness Report Serializers
# ---------------------------------------------------------------------------

class WeeklyWellnessReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeeklyWellnessReport
        fields = [
            "id",
            "week_start",
            "week_end",
            "activities_completed",
            "activities_total",
            "consistency_percentage",
            "summary",
            "strengths",
            "areas_to_watch",
            "next_week_suggestions",
            "created_at",
        ]

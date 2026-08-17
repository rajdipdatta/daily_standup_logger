from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional, List
from enum import Enum


class RoleEnum(str, Enum):
    DEVELOPER = "developer"
    PM = "pm"
    ADMIN = "admin"


class NotificationTypeEnum(str, Enum):
    BLOCKER_ALERT = "blocker_alert"
    BLOCKER_ACK = "blocker_ack"
    BLOCKER_RESOLVED = "blocker_resolved"
    REMINDER = "reminder"
    NOTE_ADDED = "note_added"
    SYSTEM = "system"


class WeekdayEnum(str, Enum):
    MON = "mon"
    TUE = "tue"
    WED = "wed"
    THU = "thu"
    FRI = "fri"
    SAT = "sat"
    SUN = "sun"


# ==================== Auth Schemas ====================
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    accessToken: str
    user: "UserResponse"


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    newPassword: str = Field(..., min_length=8)


class ResetPasswordResponse(BaseModel):
    success: bool


class ChangePasswordRequest(BaseModel):
    currentPassword: str
    newPassword: str = Field(..., min_length=8)


# ==================== User Schemas ====================
class UserBase(BaseModel):
    fullName: str = Field(..., min_length=2, max_length=100)
    email: EmailStr


class UserResponse(BaseModel):
    id: str
    fullName: str
    email: str
    roles: List[RoleEnum]
    isActive: bool
    avatarUrl: Optional[str] = None
    lastLoginAt: Optional[datetime] = None
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    fullName: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)
    roles: List[RoleEnum]

    @field_validator("roles")
    @classmethod
    def validate_roles(cls, v):
        if not v or len(v) == 0:
            raise ValueError("At least one role is required")
        return v


class UserUpdate(BaseModel):
    fullName: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    roles: Optional[List[RoleEnum]] = None
    isActive: Optional[bool] = None


class UserPreferencesResponse(BaseModel):
    userId: str
    emailReminders: bool
    blockerAlerts: bool
    ackNotifications: bool
    updatedAt: datetime

    class Config:
        from_attributes = True


class UserPreferencesUpdate(BaseModel):
    emailReminders: Optional[bool] = None
    blockerAlerts: Optional[bool] = None
    ackNotifications: Optional[bool] = None


class AvatarUploadResponse(BaseModel):
    avatarUrl: str


# ==================== Project Schemas ====================
class ProjectBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    pmUserId: str
    memberIds: Optional[List[str]] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    pmUserId: Optional[str] = None
    memberIds: Optional[List[str]] = None


class ProjectMemberResponse(BaseModel):
    id: str
    fullName: str


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    pmUser: dict  # {"id": str, "fullName": str}
    members: List[str]
    memberCount: int
    isArchived: bool
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True


class AddProjectMembersRequest(BaseModel):
    userIds: List[str]

    @field_validator("userIds")
    @classmethod
    def validate_user_ids(cls, v):
        if not v or len(v) == 0:
            raise ValueError("At least one user ID is required")
        return v


class AddProjectMembersResponse(BaseModel):
    addedCount: int


# ==================== Standup Schemas ====================
class StandupCreate(BaseModel):
    projectIds: List[str]
    completedYesterday: str = Field(..., max_length=2000)
    workingToday: str = Field(..., max_length=2000)
    blockers: Optional[str] = Field(None, max_length=2000)
    hasBlocker: Optional[bool] = False

    @field_validator("projectIds")
    @classmethod
    def validate_project_ids(cls, v):
        if not v or len(v) == 0:
            raise ValueError("At least one project ID is required")
        return v


class StandupUpdate(BaseModel):
    completedYesterday: Optional[str] = Field(None, max_length=2000)
    workingToday: Optional[str] = Field(None, max_length=2000)
    blockers: Optional[str] = Field(None, max_length=2000)
    hasBlocker: Optional[bool] = None


class StandupResponse(BaseModel):
    id: str
    userId: str
    developerName: str
    projectId: str
    projectName: str
    completedYesterday: str
    workingToday: str
    blockers: Optional[str] = None
    hasBlocker: bool
    blockerResolved: bool
    blockerAcknowledged: bool
    isLate: bool
    submittedAt: datetime
    editedAt: Optional[datetime] = None
    editWindowExpiresAt: datetime
    notes: Optional[List["PMNoteResponse"]] = None

    model_config = {"from_attributes": True}


class StandupListResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: List[StandupResponse]


# ==================== PMNote Schemas ====================
class PMNoteCreate(BaseModel):
    content: str = Field(..., max_length=1000, min_length=1)


class PMNoteUpdate(BaseModel):
    content: Optional[str] = Field(None, max_length=1000, min_length=1)


class PMNoteResponse(BaseModel):
    id: str
    standupId: str
    authorUserId: str
    authorName: Optional[str] = None
    content: str
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True


# ==================== Notification Schemas ====================
class NotificationResponse(BaseModel):
    id: str
    recipientUserId: str
    type: NotificationTypeEnum
    message: str
    actionLink: Optional[str] = None
    isRead: bool
    sentAt: datetime

    class Config:
        from_attributes = True


class NotificationListResponse(BaseModel):
    total: int
    unreadCount: int
    items: List[NotificationResponse]


# ==================== Report Schemas ====================
class ComplianceDailyData(BaseModel):
    date: str  # YYYY-MM-DD format
    submittedCount: int
    expectedCount: int


class ComplianceReportResponse(BaseModel):
    complianceRate: float
    dailyData: List[ComplianceDailyData]


class BlockerFrequencyItem(BaseModel):
    developerName: str
    blockerCount: int


class BlockerFrequencyResponse(BaseModel):
    items: List[BlockerFrequencyItem]


class WeeklySummaryItem(BaseModel):
    weekStartDate: str  # YYYY-MM-DD
    projectName: str
    submittedCount: int
    missingCount: int
    blockerCount: int


class WeeklySummaryResponse(BaseModel):
    items: List[WeeklySummaryItem]


# ==================== Settings Schemas ====================
class SystemSettingsResponse(BaseModel):
    id: str
    reminderTime: str
    remindersEnabled: bool
    cutoffTime: str
    workingDays: List[WeekdayEnum]
    holidays: List[str]  # YYYY-MM-DD format
    emailNotificationsEnabled: bool
    updatedAt: datetime

    class Config:
        from_attributes = True


class SystemSettingsUpdate(BaseModel):
    reminderTime: Optional[str] = None
    remindersEnabled: Optional[bool] = None
    cutoffTime: Optional[str] = None
    workingDays: Optional[List[WeekdayEnum]] = None
    holidays: Optional[List[str]] = None
    emailNotificationsEnabled: Optional[bool] = None


# ==================== Audit Log Schemas ====================
class AuditLogResponse(BaseModel):
    id: str
    actorUserId: str
    actorName: str
    action: str
    entityType: str
    entityId: Optional[str] = None
    metadataSummary: Optional[str] = None
    occurredAt: datetime

    class Config:
        from_attributes = True


class AuditLogListResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: List[AuditLogResponse]


# ==================== Error Schemas ====================
class ErrorResponse(BaseModel):
    error: str
    message: str


class ValidationErrorResponse(BaseModel):
    error: str
    fields: List[dict]

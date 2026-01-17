from marshmallow import Schema, fields, validate

# ======================================================
# Generic API error
# ======================================================
class ApiErrorSchema(Schema):
    msg = fields.String(required=True)


# =====================
# Users / Auth
# =====================
class UserSchema(Schema):
    id = fields.String(dump_only=True)
    email = fields.Email(dump_only=True)
    role = fields.String(dump_only=True)


class UserRegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)
    role = fields.Str(
        required=False,
        load_only=True,
        validate=validate.OneOf(["admin", "passenger"])
    )


class UserLoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)


class LoginResponseSchema(Schema):
    access_token = fields.String(required=True)
    email = fields.Email(required=True)
    role = fields.String(required=True)


class PasswordResetRequestSchema(Schema):
    email = fields.Email(required=True)


class PasswordResetSchema(Schema):
    new_password = fields.Str(required=True, load_only=True)


# ======================================================
# Stations
# ======================================================
class StationSchema(Schema):
    id = fields.String(dump_only=True)
    name = fields.String(dump_only=True)
    city = fields.String(dump_only=True)
    latitude = fields.Float(dump_only=True)
    longitude = fields.Float(dump_only=True)


class StationCreateSchema(Schema):
    name = fields.String(required=True)
    city = fields.String(allow_none=True)
    latitude = fields.Float(required=True)
    longitude = fields.Float(required=True)


# ======================================================
# Train Trips
# ======================================================
class TrainTripSchema(Schema):
    id = fields.String(dump_only=True)
    train_number = fields.String(dump_only=True)
    departure_time = fields.DateTime(dump_only=True, format="iso")
    is_weekday = fields.Boolean(dump_only=True)

    departure_station_id = fields.String(dump_only=True)
    arrival_station_id = fields.String(dump_only=True)

    departure_station = fields.Nested(StationSchema, dump_only=True)
    arrival_station = fields.Nested(StationSchema, dump_only=True)


class TrainTripCreateSchema(Schema):
    train_number = fields.String(required=True)
    departure_time = fields.DateTime(required=True, format="iso")
    is_weekday = fields.Boolean(required=True)
    departure_station_id = fields.String(required=True)
    arrival_station_id = fields.String(required=True)


# ======================================================
# User Trips
# ======================================================
class UserTripCreateSchema(Schema):
    train_trip_id = fields.String(required=True)


class UserTripSchema(Schema):
    id = fields.String(dump_only=True)
    user_id = fields.String(dump_only=True)
    train_trip_id = fields.String(dump_only=True)
    declared_at = fields.DateTime(dump_only=True, format="iso")
    train_trip = fields.Nested(TrainTripSchema, dump_only=True)



# ✅ AJOUT: schema enrichi (avec TrainTrip)
class UserTripWithTrainSchema(Schema):
    id = fields.String(dump_only=True)
    user_id = fields.String(dump_only=True)
    train_trip_id = fields.String(dump_only=True)
    declared_at = fields.DateTime(dump_only=True, format="iso")

    train_trip = fields.Nested(TrainTripSchema, dump_only=True)


class WeekdayStatusSchema(Schema):
    user_trip_id = fields.String()
    train_trip_id = fields.String()
    is_weekday = fields.Boolean()


# ======================================================
# Incentives
# ======================================================
class IncentiveSchema(Schema):
    id = fields.String(dump_only=True)
    name = fields.String(dump_only=True)
    condition = fields.String(dump_only=True)
    reward_type = fields.String(dump_only=True)
    reward_value = fields.Float(dump_only=True)
    active = fields.Boolean(dump_only=True)


class IncentiveCreateSchema(Schema):
    name = fields.String(required=True)
    condition = fields.String(required=True)
    reward_type = fields.String(required=True)
    reward_value = fields.Float(required=True)


# ======================================================
# Reward Events
# ======================================================
class RewardEventSchema(Schema):
    id = fields.String(dump_only=True)
    user_id = fields.String(dump_only=True)
    user_trip_id = fields.String(dump_only=True)
    incentive_id = fields.String(dump_only=True)
    granted_at = fields.DateTime(dump_only=True, format="iso")


# ======================================================
# Weekday Offers
# ======================================================
class WeekdayOfferSchema(Schema):
    id = fields.String(dump_only=True)
    title = fields.String(dump_only=True)
    description = fields.String(dump_only=True)
    discount_percentage = fields.Float(dump_only=True)
    valid_from = fields.DateTime(dump_only=True, format="iso")
    valid_to = fields.DateTime(dump_only=True, format="iso")
    active = fields.Boolean(dump_only=True)


class WeekdayOfferCreateSchema(Schema):
    title = fields.String(required=True)
    description = fields.String(allow_none=True)
    discount_percentage = fields.Float(required=True)
    valid_from = fields.DateTime(required=True, format="iso")
    valid_to = fields.DateTime(required=True, format="iso")


# ======================================================
# Dashboard
# ======================================================
class DashboardUserSchema(Schema):
    id = fields.String()
    email = fields.String()
    role = fields.String()


class DashboardStatsSchema(Schema):
    total_trips = fields.Integer()
    weekday_trips = fields.Integer()
    rewards_count = fields.Integer()


class DashboardRecentTripSchema(Schema):
    id = fields.String()
    train_trip_id = fields.String()
    train_number = fields.String(allow_none=True)
    is_weekday = fields.Boolean()
    declared_at = fields.DateTime(format="iso", allow_none=True)


class DashboardRewardSchema(Schema):
    id = fields.String()
    incentive_id = fields.String()
    granted_at = fields.DateTime(format="iso", allow_none=True)


class DashboardSchema(Schema):
    user = fields.Nested(DashboardUserSchema)
    stats = fields.Nested(DashboardStatsSchema)
    recent_trips = fields.List(fields.Nested(DashboardRecentTripSchema))
    rewards = fields.List(fields.Nested(DashboardRewardSchema))

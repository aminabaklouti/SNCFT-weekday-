from datetime import timedelta
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)

from scripts.db import db
from models.user import User
from models.token_blocklist import TokenBlocklistModel

from schemas import (
    UserSchema,
    UserRegisterSchema,
    UserLoginSchema,
    LoginResponseSchema,
    PasswordResetRequestSchema,
    PasswordResetSchema,
)

blp = Blueprint("auth", "auth", url_prefix="/api/auth")


# ======================================================
# Helpers
# ======================================================
def _require_role(*roles):
    claims = get_jwt()
    role = claims.get("role")
    if role not in roles:
        abort(403, message=f"Required role(s): {roles}")


# ======================================================
# Register
# ======================================================
@blp.route("/register")
class AuthRegisterResource(MethodView):

    @blp.arguments(UserRegisterSchema)
    @blp.response(201, UserSchema)
    def post(self, data):
        email = data["email"]
        password = data["password"]

        if User.query.filter_by(email=email).first():
            abort(400, message="Email already registered")

        role = data.get("role", "passenger")

        user = User(email=email, role=role)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        return user


# ======================================================
# Login
# ======================================================
@blp.route("/login")
class AuthLoginResource(MethodView):

    @blp.arguments(UserLoginSchema)
    @blp.response(200, LoginResponseSchema)
    def post(self, data):
        email = data["email"]
        password = data["password"]

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            abort(401, message="Bad credentials")

        claims = {
            "role": user.role,
            "is_admin": user.is_admin,
        }

        access_token = create_access_token(
            identity=user.id,
            additional_claims=claims,
            expires_delta=timedelta(hours=1),
        )

        refresh_token = create_refresh_token(
            identity=user.id,
            additional_claims=claims,
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "email": user.email,
            "role": user.role,
        }


# ======================================================
# Refresh token
# ======================================================
@blp.route("/refresh")
class TokenRefresh(MethodView):

    @jwt_required(refresh=True)
    def post(self):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if not user:
            abort(401, message="User not found")

        claims = {
            "role": user.role,
            "is_admin": user.is_admin,
        }

        access_token = create_access_token(
            identity=user.id,
            additional_claims=claims,
            expires_delta=timedelta(hours=1),
        )

        return {"access_token": access_token}


# ======================================================
# Logout
# ======================================================
@blp.route("/logout")
class UserLogout(MethodView):

    @jwt_required()
    def post(self):
        jti = get_jwt()["jti"]
        db.session.add(TokenBlocklistModel(jti=jti))
        db.session.commit()
        return {"message": "Successfully logged out"}


# ======================================================
# Password reset (simple & coherent)
# ======================================================
@blp.route("/password-reset/request")
class PasswordResetRequest(MethodView):

    @blp.arguments(PasswordResetRequestSchema)
    def post(self, data):
        user = User.query.filter_by(email=data["email"]).first()
        if not user:
            abort(404, message="User not found")

        reset_token = create_access_token(
            identity=user.id,
            additional_claims={"password_reset": True},
            expires_delta=timedelta(minutes=15),
        )

        return {"reset_token": reset_token}


@blp.route("/password-reset")
class PasswordResetConfirm(MethodView):

    @jwt_required()
    @blp.arguments(PasswordResetSchema)
    def post(self, data):
        claims = get_jwt()
        if not claims.get("password_reset"):
            abort(400, message="Invalid reset token")

        user = User.query.get(get_jwt_identity())
        if not user:
            abort(404, message="User not found")

        user.set_password(data["new_password"])
        db.session.commit()

        return {"message": "Password updated successfully"}


# ======================================================
# Me
# ======================================================
@blp.route("/me")
class AuthMeResource(MethodView):

    @jwt_required()
    @blp.response(200, UserSchema)
    def get(self):
        user = User.query.get(get_jwt_identity())
        if not user:
            abort(401, message="User not found")

        return user


# ======================================================
# Delete user (admin)
# ======================================================
@blp.route("/users/<string:user_id>")
class UserDelete(MethodView):

    @jwt_required()
    def delete(self, user_id):
        _require_role("admin")

        user = User.query.get(user_id)
        if not user:
            abort(404, message="User not found")

        db.session.delete(user)
        db.session.commit()

        return {"message": "User deleted successfully"}

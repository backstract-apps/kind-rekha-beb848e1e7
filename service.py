from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_featured_creators(
    request: Request,
    db: Session,
):

    query = db.query(models.FeaturedCreators)

    featured_creators_all = query.all()
    featured_creators_all = (
        [new_data.to_dict() for new_data in featured_creators_all]
        if featured_creators_all
        else featured_creators_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_creators_all": featured_creators_all},
    }
    return res


async def get_admin_actions(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminActions)

    admin_actions_all = query.all()
    admin_actions_all = (
        [new_data.to_dict() for new_data in admin_actions_all]
        if admin_actions_all
        else admin_actions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_all": admin_actions_all},
    }
    return res


async def get_sample_images(
    request: Request,
    db: Session,
):

    query = db.query(models.SampleImages)

    sample_images_all = query.all()
    sample_images_all = (
        [new_data.to_dict() for new_data in sample_images_all]
        if sample_images_all
        else sample_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sample_images_all": sample_images_all},
    }
    return res


async def get_sample_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SampleImages)
    query = query.filter(and_(models.SampleImages.id == id))

    sample_images_one = query.first()

    sample_images_one = (
        (
            sample_images_one.to_dict()
            if hasattr(sample_images_one, "to_dict")
            else vars(sample_images_one)
        )
        if sample_images_one
        else sample_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sample_images_one": sample_images_one},
    }
    return res


async def post_sample_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostSampleImages,
):
    sample_id: Union[int, float] = raw_data.sample_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "sample_id": sample_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_sample_images = models.SampleImages(**record_to_be_added)
    db.add(new_sample_images)
    db.commit()
    db.refresh(new_sample_images)
    sample_images_inserted_record = new_sample_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sample_images_inserted_record": sample_images_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhc2t3aXRodGhlbWFza0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI1YWJiYmU4ODMyYmM0YmU3OWUyYWI2ZDNjMmEwNWM3OCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBc2sgd2l0aCB0aGUgbWFzayIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTI2NDcxNSwgImV4cGlyeV90aW1lIjogMTc4MTI2NDcxNX2BmAwLeV_4ilbTTHl-3niG8AmTTdZqrkk5V6Y0jAZTzVqOPBN4GZ5E56Jp76nydNd6ixt1eVddyiaP1mxbvq0B",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a78c10dfd44e43869ba3bb00d3ca73b1",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_password_resets(
    request: Request,
    db: Session,
):

    query = db.query(models.PasswordResets)

    password_resets_all = query.all()
    password_resets_all = (
        [new_data.to_dict() for new_data in password_resets_all]
        if password_resets_all
        else password_resets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_all": password_resets_all},
    }
    return res


async def get_password_resets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PasswordResets)
    query = query.filter(and_(models.PasswordResets.id == id))

    password_resets_one = query.first()

    password_resets_one = (
        (
            password_resets_one.to_dict()
            if hasattr(password_resets_one, "to_dict")
            else vars(password_resets_one)
        )
        if password_resets_one
        else password_resets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_one": password_resets_one},
    }
    return res


async def get_interactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Interactions)

    interactions_all = query.all()
    interactions_all = (
        [new_data.to_dict() for new_data in interactions_all]
        if interactions_all
        else interactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interactions_all": interactions_all},
    }
    return res


async def get_interactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Interactions)
    query = query.filter(and_(models.Interactions.id == id))

    interactions_one = query.first()

    interactions_one = (
        (
            interactions_one.to_dict()
            if hasattr(interactions_one, "to_dict")
            else vars(interactions_one)
        )
        if interactions_one
        else interactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interactions_one": interactions_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """2GrCupfUbK4V6qdS5rszH8hJLgHo6cYMRychphrCIng="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_samples(
    request: Request,
    db: Session,
):

    query = db.query(models.Samples)

    samples_all = query.all()
    samples_all = (
        [new_data.to_dict() for new_data in samples_all] if samples_all else samples_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"samples_all": samples_all},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def put_sample_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSampleImagesId,
):
    id: str = raw_data.id
    sample_id: Union[int, float] = raw_data.sample_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SampleImages)
    query = query.filter(and_(models.SampleImages.id == id))
    sample_images_edited_record = query.first()

    if sample_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "sample_id": sample_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(sample_images_edited_record, key, value)

        db.commit()

        db.refresh(sample_images_edited_record)

        sample_images_edited_record = (
            sample_images_edited_record.to_dict()
            if hasattr(sample_images_edited_record, "to_dict")
            else vars(sample_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sample_images_edited_record": sample_images_edited_record},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_admin_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))

    admin_actions_one = query.first()

    admin_actions_one = (
        (
            admin_actions_one.to_dict()
            if hasattr(admin_actions_one, "to_dict")
            else vars(admin_actions_one)
        )
        if admin_actions_one
        else admin_actions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_one": admin_actions_one},
    }
    return res


async def post_admin_actions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminActions,
):
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_type: str = raw_data.target_type
    target_id: Union[int, float] = raw_data.target_id
    reason: str = raw_data.reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "reason": reason,
        "target_id": target_id,
        "action_type": action_type,
        "target_type": target_type,
        "admin_user_id": admin_user_id,
        "created_at_dt": created_at_dt,
    }
    new_admin_actions = models.AdminActions(**record_to_be_added)
    db.add(new_admin_actions)
    db.commit()
    db.refresh(new_admin_actions)
    admin_actions_inserted_record = new_admin_actions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_inserted_record": admin_actions_inserted_record},
    }
    return res


async def get_samples_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Samples)
    query = query.filter(and_(models.Samples.id == id))

    samples_one = query.first()

    samples_one = (
        (
            samples_one.to_dict()
            if hasattr(samples_one, "to_dict")
            else vars(samples_one)
        )
        if samples_one
        else samples_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"samples_one": samples_one},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def delete_sample_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SampleImages)
    query = query.filter(and_(models.SampleImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sample_images_deleted = record_to_delete.to_dict()
    else:
        sample_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sample_images_deleted": sample_images_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_name: str = raw_data.icon_name
    description: str = raw_data.description
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "icon_name": icon_name,
        "is_active": is_active,
        "sort_order": sort_order,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def post_password_resets(
    request: Request,
    db: Session,
    raw_data: schemas.PostPasswordResets,
):
    user_id: Union[int, float] = raw_data.user_id
    reset_token: str = raw_data.reset_token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    used: Union[int, float] = raw_data.used
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "used": used,
        "user_id": user_id,
        "reset_token": reset_token,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_password_resets = models.PasswordResets(**record_to_be_added)
    db.add(new_password_resets)
    db.commit()
    db.refresh(new_password_resets)
    password_resets_inserted_record = new_password_resets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_inserted_record": password_resets_inserted_record},
    }
    return res


async def post_samples(
    request: Request,
    db: Session,
    raw_data: schemas.PostSamples,
):
    creator_id: Union[int, float] = raw_data.creator_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    description: str = raw_data.description
    preview_image_url: str = raw_data.preview_image_url
    game: str = raw_data.game
    price: Union[int, float] = raw_data.price
    contact_gmail: str = raw_data.contact_gmail
    contact_discord: str = raw_data.contact_discord
    status: str = raw_data.status
    rejection_reason: str = raw_data.rejection_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "game": game,
        "price": price,
        "title": title,
        "status": status,
        "creator_id": creator_id,
        "category_id": category_id,
        "description": description,
        "contact_gmail": contact_gmail,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "contact_discord": contact_discord,
        "rejection_reason": rejection_reason,
        "preview_image_url": preview_image_url,
    }
    new_samples = models.Samples(**record_to_be_added)
    db.add(new_samples)
    db.commit()
    db.refresh(new_samples)
    samples_inserted_record = new_samples.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"samples_inserted_record": samples_inserted_record},
    }
    return res


async def put_samples_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSamplesId,
):
    id: str = raw_data.id
    creator_id: Union[int, float] = raw_data.creator_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    description: str = raw_data.description
    preview_image_url: str = raw_data.preview_image_url
    game: str = raw_data.game
    price: Union[int, float] = raw_data.price
    contact_gmail: str = raw_data.contact_gmail
    contact_discord: str = raw_data.contact_discord
    status: str = raw_data.status
    rejection_reason: str = raw_data.rejection_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Samples)
    query = query.filter(and_(models.Samples.id == id))
    samples_edited_record = query.first()

    if samples_edited_record:
        for key, value in {
            "id": id,
            "game": game,
            "price": price,
            "title": title,
            "status": status,
            "creator_id": creator_id,
            "category_id": category_id,
            "description": description,
            "contact_gmail": contact_gmail,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "contact_discord": contact_discord,
            "rejection_reason": rejection_reason,
            "preview_image_url": preview_image_url,
        }.items():
            setattr(samples_edited_record, key, value)

        db.commit()

        db.refresh(samples_edited_record)

        samples_edited_record = (
            samples_edited_record.to_dict()
            if hasattr(samples_edited_record, "to_dict")
            else vars(samples_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"samples_edited_record": samples_edited_record},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    discord_username: str = raw_data.discord_username
    gmail_address: str = raw_data.gmail_address
    is_featured: Union[int, float] = raw_data.is_featured
    is_banned: Union[int, float] = raw_data.is_banned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "username": username,
        "is_banned": is_banned,
        "avatar_url": avatar_url,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
        "gmail_address": gmail_address,
        "updated_at_dt": updated_at_dt,
        "discord_username": discord_username,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    discord_username: str = raw_data.discord_username
    gmail_address: str = raw_data.gmail_address
    is_featured: Union[int, float] = raw_data.is_featured
    is_banned: Union[int, float] = raw_data.is_banned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "username": username,
            "is_banned": is_banned,
            "avatar_url": avatar_url,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
            "gmail_address": gmail_address,
            "updated_at_dt": updated_at_dt,
            "discord_username": discord_username,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_featured_creators_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FeaturedCreators)
    query = query.filter(and_(models.FeaturedCreators.id == id))

    featured_creators_one = query.first()

    featured_creators_one = (
        (
            featured_creators_one.to_dict()
            if hasattr(featured_creators_one, "to_dict")
            else vars(featured_creators_one)
        )
        if featured_creators_one
        else featured_creators_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_creators_one": featured_creators_one},
    }
    return res


async def post_featured_creators(
    request: Request,
    db: Session,
    raw_data: schemas.PostFeaturedCreators,
):
    user_id: Union[int, float] = raw_data.user_id
    featured_by_user_id: Union[int, float] = raw_data.featured_by_user_id
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "updated_at_dt": updated_at_dt,
        "featured_by_user_id": featured_by_user_id,
    }
    new_featured_creators = models.FeaturedCreators(**record_to_be_added)
    db.add(new_featured_creators)
    db.commit()
    db.refresh(new_featured_creators)
    featured_creators_inserted_record = new_featured_creators.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "featured_creators_inserted_record": featured_creators_inserted_record
        },
    }
    return res


async def delete_samples_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Samples)
    query = query.filter(and_(models.Samples.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        samples_deleted = record_to_delete.to_dict()
    else:
        samples_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"samples_deleted": samples_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    icon_name: str = raw_data.icon_name
    description: str = raw_data.description
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "icon_name": icon_name,
            "is_active": is_active,
            "sort_order": sort_order,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def put_password_resets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPasswordResetsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    reset_token: str = raw_data.reset_token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    used: Union[int, float] = raw_data.used
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PasswordResets)
    query = query.filter(and_(models.PasswordResets.id == id))
    password_resets_edited_record = query.first()

    if password_resets_edited_record:
        for key, value in {
            "id": id,
            "used": used,
            "user_id": user_id,
            "reset_token": reset_token,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(password_resets_edited_record, key, value)

        db.commit()

        db.refresh(password_resets_edited_record)

        password_resets_edited_record = (
            password_resets_edited_record.to_dict()
            if hasattr(password_resets_edited_record, "to_dict")
            else vars(password_resets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_edited_record": password_resets_edited_record},
    }
    return res


async def post_interactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostInteractions,
):
    user_id: Union[int, float] = raw_data.user_id
    sample_id: Union[int, float] = raw_data.sample_id
    type: str = raw_data.type
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "content": content,
        "user_id": user_id,
        "sample_id": sample_id,
        "created_at_dt": created_at_dt,
    }
    new_interactions = models.Interactions(**record_to_be_added)
    db.add(new_interactions)
    db.commit()
    db.refresh(new_interactions)
    interactions_inserted_record = new_interactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interactions_inserted_record": interactions_inserted_record},
    }
    return res


async def put_interactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInteractionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    sample_id: Union[int, float] = raw_data.sample_id
    type: str = raw_data.type
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Interactions)
    query = query.filter(and_(models.Interactions.id == id))
    interactions_edited_record = query.first()

    if interactions_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "content": content,
            "user_id": user_id,
            "sample_id": sample_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(interactions_edited_record, key, value)

        db.commit()

        db.refresh(interactions_edited_record)

        interactions_edited_record = (
            interactions_edited_record.to_dict()
            if hasattr(interactions_edited_record, "to_dict")
            else vars(interactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interactions_edited_record": interactions_edited_record},
    }
    return res


async def delete_interactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Interactions)
    query = query.filter(and_(models.Interactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        interactions_deleted = record_to_delete.to_dict()
    else:
        interactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"interactions_deleted": interactions_deleted},
    }
    return res


async def put_featured_creators_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFeaturedCreatorsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    featured_by_user_id: Union[int, float] = raw_data.featured_by_user_id
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FeaturedCreators)
    query = query.filter(and_(models.FeaturedCreators.id == id))
    featured_creators_edited_record = query.first()

    if featured_creators_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "updated_at_dt": updated_at_dt,
            "featured_by_user_id": featured_by_user_id,
        }.items():
            setattr(featured_creators_edited_record, key, value)

        db.commit()

        db.refresh(featured_creators_edited_record)

        featured_creators_edited_record = (
            featured_creators_edited_record.to_dict()
            if hasattr(featured_creators_edited_record, "to_dict")
            else vars(featured_creators_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_creators_edited_record": featured_creators_edited_record},
    }
    return res


async def delete_featured_creators_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FeaturedCreators)
    query = query.filter(and_(models.FeaturedCreators.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        featured_creators_deleted = record_to_delete.to_dict()
    else:
        featured_creators_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_creators_deleted": featured_creators_deleted},
    }
    return res


async def put_admin_actions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminActionsId,
):
    id: str = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_type: str = raw_data.target_type
    target_id: Union[int, float] = raw_data.target_id
    reason: str = raw_data.reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))
    admin_actions_edited_record = query.first()

    if admin_actions_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "target_id": target_id,
            "action_type": action_type,
            "target_type": target_type,
            "admin_user_id": admin_user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(admin_actions_edited_record, key, value)

        db.commit()

        db.refresh(admin_actions_edited_record)

        admin_actions_edited_record = (
            admin_actions_edited_record.to_dict()
            if hasattr(admin_actions_edited_record, "to_dict")
            else vars(admin_actions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_edited_record": admin_actions_edited_record},
    }
    return res


async def delete_admin_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_actions_deleted = record_to_delete.to_dict()
    else:
        admin_actions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_deleted": admin_actions_deleted},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def delete_password_resets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PasswordResets)
    query = query.filter(and_(models.PasswordResets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        password_resets_deleted = record_to_delete.to_dict()
    else:
        password_resets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"password_resets_deleted": password_resets_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """2GrCupfUbK4V6qdS5rszH8hJLgHo6cYMRychphrCIng=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """2GrCupfUbK4V6qdS5rszH8hJLgHo6cYMRychphrCIng="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res

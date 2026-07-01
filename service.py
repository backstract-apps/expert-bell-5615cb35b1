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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.Follows)

    follows_all = query.all()
    follows_all = (
        [new_data.to_dict() for new_data in follows_all] if follows_all else follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_all": follows_all},
    }
    return res


async def get_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Reactions)

    reactions_all = query.all()
    reactions_all = (
        [new_data.to_dict() for new_data in reactions_all]
        if reactions_all
        else reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_all": reactions_all},
    }
    return res


async def get_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    reactions_one = query.first()

    reactions_one = (
        (
            reactions_one.to_dict()
            if hasattr(reactions_one, "to_dict")
            else vars(reactions_one)
        )
        if reactions_one
        else reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_one": reactions_one},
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


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def get_challenge_submissions(
    request: Request,
    db: Session,
):

    query = db.query(models.ChallengeSubmissions)

    challenge_submissions_all = query.all()
    challenge_submissions_all = (
        [new_data.to_dict() for new_data in challenge_submissions_all]
        if challenge_submissions_all
        else challenge_submissions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenge_submissions_all": challenge_submissions_all},
    }
    return res


async def get_challenge_submissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChallengeSubmissions)
    query = query.filter(and_(models.ChallengeSubmissions.id == id))

    challenge_submissions_one = query.first()

    challenge_submissions_one = (
        (
            challenge_submissions_one.to_dict()
            if hasattr(challenge_submissions_one, "to_dict")
            else vars(challenge_submissions_one)
        )
        if challenge_submissions_one
        else challenge_submissions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenge_submissions_one": challenge_submissions_one},
    }
    return res


async def get_challenges(
    request: Request,
    db: Session,
):

    query = db.query(models.Challenges)

    challenges_all = query.all()
    challenges_all = (
        [new_data.to_dict() for new_data in challenges_all]
        if challenges_all
        else challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_all": challenges_all},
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


async def get_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.Posts)

    posts_all = query.all()
    posts_all = (
        [new_data.to_dict() for new_data in posts_all] if posts_all else posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_all": posts_all},
    }
    return res


async def get_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    posts_one = query.first()

    posts_one = (
        (posts_one.to_dict() if hasattr(posts_one, "to_dict") else vars(posts_one))
        if posts_one
        else posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_one": posts_one},
    }
    return res


async def get_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    content_text: str = raw_data.content_text
    doodle_reply_url: str = raw_data.doodle_reply_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "content_text": content_text,
        "created_at_dt": created_at_dt,
        "doodle_reply_url": doodle_reply_url,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
    }
    return res


async def post_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostReactions,
):
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "reaction_type": reaction_type,
    }
    new_reactions = models.Reactions(**record_to_be_added)
    db.add(new_reactions)
    db.commit()
    db.refresh(new_reactions)
    reactions_inserted_record = new_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_inserted_record": reactions_inserted_record},
    }
    return res


async def put_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReactionsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    reaction_type: str = raw_data.reaction_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))
    reactions_edited_record = query.first()

    if reactions_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "reaction_type": reaction_type,
        }.items():
            setattr(reactions_edited_record, key, value)

        db.commit()

        db.refresh(reactions_edited_record)

        reactions_edited_record = (
            reactions_edited_record.to_dict()
            if hasattr(reactions_edited_record, "to_dict")
            else vars(reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_edited_record": reactions_edited_record},
    }
    return res


async def delete_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reactions_deleted = record_to_delete.to_dict()
    else:
        reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_deleted": reactions_deleted},
    }
    return res


async def get_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))

    follows_one = query.first()

    follows_one = (
        (
            follows_one.to_dict()
            if hasattr(follows_one, "to_dict")
            else vars(follows_one)
        )
        if follows_one
        else follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_one": follows_one},
    }
    return res


async def post_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostFollows,
):
    follower_user_id: Union[int, float] = raw_data.follower_user_id
    following_user_id: Union[int, float] = raw_data.following_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "created_at_dt": created_at_dt,
        "follower_user_id": follower_user_id,
        "following_user_id": following_user_id,
    }
    new_follows = models.Follows(**record_to_be_added)
    db.add(new_follows)
    db.commit()
    db.refresh(new_follows)
    follows_inserted_record = new_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_inserted_record": follows_inserted_record},
    }
    return res


async def put_follows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFollowsId,
):
    id: str = raw_data.id
    follower_user_id: Union[int, float] = raw_data.follower_user_id
    following_user_id: Union[int, float] = raw_data.following_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))
    follows_edited_record = query.first()

    if follows_edited_record:
        for key, value in {
            "id": id,
            "created_at_dt": created_at_dt,
            "follower_user_id": follower_user_id,
            "following_user_id": following_user_id,
        }.items():
            setattr(follows_edited_record, key, value)

        db.commit()

        db.refresh(follows_edited_record)

        follows_edited_record = (
            follows_edited_record.to_dict()
            if hasattr(follows_edited_record, "to_dict")
            else vars(follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_edited_record": follows_edited_record},
    }
    return res


async def delete_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Follows)
    query = query.filter(and_(models.Follows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        follows_deleted = record_to_delete.to_dict()
    else:
        follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"follows_deleted": follows_deleted},
    }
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


async def get_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Challenges)
    query = query.filter(and_(models.Challenges.id == id))

    challenges_one = query.first()

    challenges_one = (
        (
            challenges_one.to_dict()
            if hasattr(challenges_one, "to_dict")
            else vars(challenges_one)
        )
        if challenges_one
        else challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_one": challenges_one},
    }
    return res


async def post_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostChallenges,
):
    title: str = raw_data.title
    description: str = raw_data.description
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    submission_count: Union[int, float] = raw_data.submission_count
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "description": description,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "submission_count": submission_count,
        "created_by_user_id": created_by_user_id,
    }
    new_challenges = models.Challenges(**record_to_be_added)
    db.add(new_challenges)
    db.commit()
    db.refresh(new_challenges)
    challenges_inserted_record = new_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_inserted_record": challenges_inserted_record},
    }
    return res


async def put_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChallengesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    submission_count: Union[int, float] = raw_data.submission_count
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Challenges)
    query = query.filter(and_(models.Challenges.id == id))
    challenges_edited_record = query.first()

    if challenges_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "description": description,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "submission_count": submission_count,
            "created_by_user_id": created_by_user_id,
        }.items():
            setattr(challenges_edited_record, key, value)

        db.commit()

        db.refresh(challenges_edited_record)

        challenges_edited_record = (
            challenges_edited_record.to_dict()
            if hasattr(challenges_edited_record, "to_dict")
            else vars(challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_edited_record": challenges_edited_record},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "follower_count": follower_count,
        "following_count": following_count,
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
    bio: str = raw_data.bio
    avatar_url: str = raw_data.avatar_url
    follower_count: Union[int, float] = raw_data.follower_count
    following_count: Union[int, float] = raw_data.following_count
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
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "follower_count": follower_count,
            "following_count": following_count,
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

    secret_key = """inFZZSn4BPbsJUW-khRNJXyODquULPSfZGMdfobNwK0="""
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


async def post_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostPosts,
):
    user_id: Union[int, float] = raw_data.user_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    visibility: str = raw_data.visibility
    reaction_count: Union[int, float] = raw_data.reaction_count
    comment_count: Union[int, float] = raw_data.comment_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "caption": caption,
        "user_id": user_id,
        "image_url": image_url,
        "visibility": visibility,
        "comment_count": comment_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "reaction_count": reaction_count,
    }
    new_posts = models.Posts(**record_to_be_added)
    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)
    posts_inserted_record = new_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_inserted_record": posts_inserted_record},
    }
    return res


async def put_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPostsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    visibility: str = raw_data.visibility
    reaction_count: Union[int, float] = raw_data.reaction_count
    comment_count: Union[int, float] = raw_data.comment_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))
    posts_edited_record = query.first()

    if posts_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "user_id": user_id,
            "image_url": image_url,
            "visibility": visibility,
            "comment_count": comment_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "reaction_count": reaction_count,
        }.items():
            setattr(posts_edited_record, key, value)

        db.commit()

        db.refresh(posts_edited_record)

        posts_edited_record = (
            posts_edited_record.to_dict()
            if hasattr(posts_edited_record, "to_dict")
            else vars(posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_edited_record": posts_edited_record},
    }
    return res


async def delete_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Posts)
    query = query.filter(and_(models.Posts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        posts_deleted = record_to_delete.to_dict()
    else:
        posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"posts_deleted": posts_deleted},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: str = raw_data.id
    post_id: Union[int, float] = raw_data.post_id
    user_id: Union[int, float] = raw_data.user_id
    content_text: str = raw_data.content_text
    doodle_reply_url: str = raw_data.doodle_reply_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "user_id": user_id,
            "content_text": content_text,
            "created_at_dt": created_at_dt,
            "doodle_reply_url": doodle_reply_url,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def delete_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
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

    secret_key = """inFZZSn4BPbsJUW-khRNJXyODquULPSfZGMdfobNwK0="""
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


async def post_challenge_submissions(
    request: Request,
    db: Session,
    raw_data: schemas.PostChallengeSubmissions,
):
    challenge_id: Union[int, float] = raw_data.challenge_id
    post_id: Union[int, float] = raw_data.post_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "post_id": post_id,
        "challenge_id": challenge_id,
        "created_at_dt": created_at_dt,
    }
    new_challenge_submissions = models.ChallengeSubmissions(**record_to_be_added)
    db.add(new_challenge_submissions)
    db.commit()
    db.refresh(new_challenge_submissions)
    challenge_submissions_inserted_record = new_challenge_submissions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "challenge_submissions_inserted_record": challenge_submissions_inserted_record
        },
    }
    return res


async def put_challenge_submissions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChallengeSubmissionsId,
):
    id: str = raw_data.id
    challenge_id: Union[int, float] = raw_data.challenge_id
    post_id: Union[int, float] = raw_data.post_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChallengeSubmissions)
    query = query.filter(and_(models.ChallengeSubmissions.id == id))
    challenge_submissions_edited_record = query.first()

    if challenge_submissions_edited_record:
        for key, value in {
            "id": id,
            "post_id": post_id,
            "challenge_id": challenge_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(challenge_submissions_edited_record, key, value)

        db.commit()

        db.refresh(challenge_submissions_edited_record)

        challenge_submissions_edited_record = (
            challenge_submissions_edited_record.to_dict()
            if hasattr(challenge_submissions_edited_record, "to_dict")
            else vars(challenge_submissions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "challenge_submissions_edited_record": challenge_submissions_edited_record
        },
    }
    return res


async def delete_challenge_submissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChallengeSubmissions)
    query = query.filter(and_(models.ChallengeSubmissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        challenge_submissions_deleted = record_to_delete.to_dict()
    else:
        challenge_submissions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenge_submissions_deleted": challenge_submissions_deleted},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    recipient_user_id: Union[int, float] = raw_data.recipient_user_id
    actor_user_id: Union[int, float] = raw_data.actor_user_id
    notification_type: str = raw_data.notification_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "actor_user_id": actor_user_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
        "recipient_user_id": recipient_user_id,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    recipient_user_id: Union[int, float] = raw_data.recipient_user_id
    actor_user_id: Union[int, float] = raw_data.actor_user_id
    notification_type: str = raw_data.notification_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "actor_user_id": actor_user_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
            "recipient_user_id": recipient_user_id,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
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
            """inFZZSn4BPbsJUW-khRNJXyODquULPSfZGMdfobNwK0=""",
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


async def delete_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Challenges)
    query = query.filter(and_(models.Challenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        challenges_deleted = record_to_delete.to_dict()
    else:
        challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_deleted": challenges_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrZXNoYXYuc2hhcm1hQG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI0NGFjNTA2NmRiODE0ZWZjYmI2ZDJlZDY1ZDRiYjk2OCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzQ4NDc4MCwgImV4cGlyeV90aW1lIjogMTc4MzQ4NDc4MH3nkRTU5ZGzf5INNhbxhpOd0OjPbWT8mFfYzJusxj9Fn94RYiNV3Efay6jkY0Y_wBUAK7Gs68_1C_6RkxB8zAQL",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_06fd865a1c324030a90aa5e918e6fa65",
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

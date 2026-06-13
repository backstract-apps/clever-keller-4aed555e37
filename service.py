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


async def get_levels(
    request: Request,
    db: Session,
):

    query = db.query(models.Levels)

    levels_all = query.all()
    levels_all = (
        [new_data.to_dict() for new_data in levels_all] if levels_all else levels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"levels_all": levels_all},
    }
    return res


async def get_power_ups(
    request: Request,
    db: Session,
):

    query = db.query(models.PowerUps)

    power_ups_all = query.all()
    power_ups_all = (
        [new_data.to_dict() for new_data in power_ups_all]
        if power_ups_all
        else power_ups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_all": power_ups_all},
    }
    return res


async def get_power_ups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PowerUps)
    query = query.filter(and_(models.PowerUps.id == id))

    power_ups_one = query.first()

    power_ups_one = (
        (
            power_ups_one.to_dict()
            if hasattr(power_ups_one, "to_dict")
            else vars(power_ups_one)
        )
        if power_ups_one
        else power_ups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_one": power_ups_one},
    }
    return res


async def get_levels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Levels)
    query = query.filter(and_(models.Levels.id == id))

    levels_one = query.first()

    levels_one = (
        (levels_one.to_dict() if hasattr(levels_one, "to_dict") else vars(levels_one))
        if levels_one
        else levels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"levels_one": levels_one},
    }
    return res


async def post_levels(
    request: Request,
    db: Session,
    raw_data: schemas.PostLevels,
):
    level_number: Union[int, float] = raw_data.level_number
    mode_type: str = raw_data.mode_type
    difficulty_band: str = raw_data.difficulty_band
    grid_size: Union[int, float] = raw_data.grid_size
    dot_pairs_json: str = raw_data.dot_pairs_json
    time_limit_ms: Union[int, float] = raw_data.time_limit_ms
    base_score: Union[int, float] = raw_data.base_score
    hints_allowed: Union[int, float] = raw_data.hints_allowed
    is_endless_seed: Union[int, float] = raw_data.is_endless_seed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "grid_size": grid_size,
        "mode_type": mode_type,
        "base_score": base_score,
        "level_number": level_number,
        "created_at_dt": created_at_dt,
        "hints_allowed": hints_allowed,
        "time_limit_ms": time_limit_ms,
        "dot_pairs_json": dot_pairs_json,
        "difficulty_band": difficulty_band,
        "is_endless_seed": is_endless_seed,
    }
    new_levels = models.Levels(**record_to_be_added)
    db.add(new_levels)
    db.commit()
    db.refresh(new_levels)
    levels_inserted_record = new_levels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"levels_inserted_record": levels_inserted_record},
    }
    return res


async def put_levels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLevelsId,
):
    id: str = raw_data.id
    level_number: Union[int, float] = raw_data.level_number
    mode_type: str = raw_data.mode_type
    difficulty_band: str = raw_data.difficulty_band
    grid_size: Union[int, float] = raw_data.grid_size
    dot_pairs_json: str = raw_data.dot_pairs_json
    time_limit_ms: Union[int, float] = raw_data.time_limit_ms
    base_score: Union[int, float] = raw_data.base_score
    hints_allowed: Union[int, float] = raw_data.hints_allowed
    is_endless_seed: Union[int, float] = raw_data.is_endless_seed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Levels)
    query = query.filter(and_(models.Levels.id == id))
    levels_edited_record = query.first()

    if levels_edited_record:
        for key, value in {
            "id": id,
            "grid_size": grid_size,
            "mode_type": mode_type,
            "base_score": base_score,
            "level_number": level_number,
            "created_at_dt": created_at_dt,
            "hints_allowed": hints_allowed,
            "time_limit_ms": time_limit_ms,
            "dot_pairs_json": dot_pairs_json,
            "difficulty_band": difficulty_band,
            "is_endless_seed": is_endless_seed,
        }.items():
            setattr(levels_edited_record, key, value)

        db.commit()

        db.refresh(levels_edited_record)

        levels_edited_record = (
            levels_edited_record.to_dict()
            if hasattr(levels_edited_record, "to_dict")
            else vars(levels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"levels_edited_record": levels_edited_record},
    }
    return res


async def delete_levels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Levels)
    query = query.filter(and_(models.Levels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        levels_deleted = record_to_delete.to_dict()
    else:
        levels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"levels_deleted": levels_deleted},
    }
    return res


async def post_power_ups(
    request: Request,
    db: Session,
    raw_data: schemas.PostPowerUps,
):
    key: str = raw_data.key
    label: str = raw_data.label
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    effect_duration_ms: Union[int, float] = raw_data.effect_duration_ms
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "key": key,
        "label": label,
        "cost_gems": cost_gems,
        "cost_coins": cost_coins,
        "description": description,
        "created_at_dt": created_at_dt,
        "effect_duration_ms": effect_duration_ms,
    }
    new_power_ups = models.PowerUps(**record_to_be_added)
    db.add(new_power_ups)
    db.commit()
    db.refresh(new_power_ups)
    power_ups_inserted_record = new_power_ups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_inserted_record": power_ups_inserted_record},
    }
    return res


async def put_power_ups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPowerUpsId,
):
    id: str = raw_data.id
    key: str = raw_data.key
    label: str = raw_data.label
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    effect_duration_ms: Union[int, float] = raw_data.effect_duration_ms
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PowerUps)
    query = query.filter(and_(models.PowerUps.id == id))
    power_ups_edited_record = query.first()

    if power_ups_edited_record:
        for key, value in {
            "id": id,
            "key": key,
            "label": label,
            "cost_gems": cost_gems,
            "cost_coins": cost_coins,
            "description": description,
            "created_at_dt": created_at_dt,
            "effect_duration_ms": effect_duration_ms,
        }.items():
            setattr(power_ups_edited_record, key, value)

        db.commit()

        db.refresh(power_ups_edited_record)

        power_ups_edited_record = (
            power_ups_edited_record.to_dict()
            if hasattr(power_ups_edited_record, "to_dict")
            else vars(power_ups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_edited_record": power_ups_edited_record},
    }
    return res


async def delete_power_ups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PowerUps)
    query = query.filter(and_(models.PowerUps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        power_ups_deleted = record_to_delete.to_dict()
    else:
        power_ups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_deleted": power_ups_deleted},
    }
    return res


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def get_notification_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationLogs)

    notification_logs_all = query.all()
    notification_logs_all = (
        [new_data.to_dict() for new_data in notification_logs_all]
        if notification_logs_all
        else notification_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_all": notification_logs_all},
    }
    return res


async def get_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    notification_logs_one = query.first()

    notification_logs_one = (
        (
            notification_logs_one.to_dict()
            if hasattr(notification_logs_one, "to_dict")
            else vars(notification_logs_one)
        )
        if notification_logs_one
        else notification_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_one": notification_logs_one},
    }
    return res


async def post_notification_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationLogs,
):
    profile_id: Union[int, float] = raw_data.profile_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    scheduled_for_dt: str = convert_to_datetime(raw_data.scheduled_for_dt)
    delivered_at_dt: str = convert_to_datetime(raw_data.delivered_at_dt)
    opened: Union[int, float] = raw_data.opened
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "opened": opened,
        "profile_id": profile_id,
        "created_at_dt": created_at_dt,
        "delivered_at_dt": delivered_at_dt,
        "scheduled_for_dt": scheduled_for_dt,
        "notification_type": notification_type,
    }
    new_notification_logs = models.NotificationLogs(**record_to_be_added)
    db.add(new_notification_logs)
    db.commit()
    db.refresh(new_notification_logs)
    notification_logs_inserted_record = new_notification_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_logs_inserted_record": notification_logs_inserted_record
        },
    }
    return res


async def put_notification_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationLogsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    scheduled_for_dt: str = convert_to_datetime(raw_data.scheduled_for_dt)
    delivered_at_dt: str = convert_to_datetime(raw_data.delivered_at_dt)
    opened: Union[int, float] = raw_data.opened
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))
    notification_logs_edited_record = query.first()

    if notification_logs_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "opened": opened,
            "profile_id": profile_id,
            "created_at_dt": created_at_dt,
            "delivered_at_dt": delivered_at_dt,
            "scheduled_for_dt": scheduled_for_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notification_logs_edited_record, key, value)

        db.commit()

        db.refresh(notification_logs_edited_record)

        notification_logs_edited_record = (
            notification_logs_edited_record.to_dict()
            if hasattr(notification_logs_edited_record, "to_dict")
            else vars(notification_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_edited_record": notification_logs_edited_record},
    }
    return res


async def get_leaderboard_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardSnapshots)

    leaderboard_snapshots_all = query.all()
    leaderboard_snapshots_all = (
        [new_data.to_dict() for new_data in leaderboard_snapshots_all]
        if leaderboard_snapshots_all
        else leaderboard_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_snapshots_all": leaderboard_snapshots_all},
    }
    return res


async def delete_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_logs_deleted = record_to_delete.to_dict()
    else:
        notification_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_deleted": notification_logs_deleted},
    }
    return res


async def get_achievement_definitions(
    request: Request,
    db: Session,
):

    query = db.query(models.AchievementDefinitions)

    achievement_definitions_all = query.all()
    achievement_definitions_all = (
        [new_data.to_dict() for new_data in achievement_definitions_all]
        if achievement_definitions_all
        else achievement_definitions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievement_definitions_all": achievement_definitions_all},
    }
    return res


async def get_achievement_definitions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AchievementDefinitions)
    query = query.filter(and_(models.AchievementDefinitions.id == id))

    achievement_definitions_one = query.first()

    achievement_definitions_one = (
        (
            achievement_definitions_one.to_dict()
            if hasattr(achievement_definitions_one, "to_dict")
            else vars(achievement_definitions_one)
        )
        if achievement_definitions_one
        else achievement_definitions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievement_definitions_one": achievement_definitions_one},
    }
    return res


async def post_achievement_definitions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievementDefinitions,
):
    category: str = raw_data.category
    title: str = raw_data.title
    description: str = raw_data.description
    icon_asset: str = raw_data.icon_asset
    unlock_condition_json: str = raw_data.unlock_condition_json
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_gems: Union[int, float] = raw_data.reward_gems
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "category": category,
        "icon_asset": icon_asset,
        "description": description,
        "reward_gems": reward_gems,
        "reward_coins": reward_coins,
        "created_at_dt": created_at_dt,
        "unlock_condition_json": unlock_condition_json,
    }
    new_achievement_definitions = models.AchievementDefinitions(**record_to_be_added)
    db.add(new_achievement_definitions)
    db.commit()
    db.refresh(new_achievement_definitions)
    achievement_definitions_inserted_record = new_achievement_definitions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "achievement_definitions_inserted_record": achievement_definitions_inserted_record
        },
    }
    return res


async def get_player_theme_unlocks(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerThemeUnlocks)

    player_theme_unlocks_all = query.all()
    player_theme_unlocks_all = (
        [new_data.to_dict() for new_data in player_theme_unlocks_all]
        if player_theme_unlocks_all
        else player_theme_unlocks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_theme_unlocks_all": player_theme_unlocks_all},
    }
    return res


async def put_achievement_definitions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementDefinitionsId,
):
    id: str = raw_data.id
    category: str = raw_data.category
    title: str = raw_data.title
    description: str = raw_data.description
    icon_asset: str = raw_data.icon_asset
    unlock_condition_json: str = raw_data.unlock_condition_json
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_gems: Union[int, float] = raw_data.reward_gems
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AchievementDefinitions)
    query = query.filter(and_(models.AchievementDefinitions.id == id))
    achievement_definitions_edited_record = query.first()

    if achievement_definitions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "category": category,
            "icon_asset": icon_asset,
            "description": description,
            "reward_gems": reward_gems,
            "reward_coins": reward_coins,
            "created_at_dt": created_at_dt,
            "unlock_condition_json": unlock_condition_json,
        }.items():
            setattr(achievement_definitions_edited_record, key, value)

        db.commit()

        db.refresh(achievement_definitions_edited_record)

        achievement_definitions_edited_record = (
            achievement_definitions_edited_record.to_dict()
            if hasattr(achievement_definitions_edited_record, "to_dict")
            else vars(achievement_definitions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "achievement_definitions_edited_record": achievement_definitions_edited_record
        },
    }
    return res


async def delete_achievement_definitions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AchievementDefinitions)
    query = query.filter(and_(models.AchievementDefinitions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievement_definitions_deleted = record_to_delete.to_dict()
    else:
        achievement_definitions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievement_definitions_deleted": achievement_definitions_deleted},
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


async def get_endless_mode_runs(
    request: Request,
    db: Session,
):

    query = db.query(models.EndlessModeRuns)

    endless_mode_runs_all = query.all()
    endless_mode_runs_all = (
        [new_data.to_dict() for new_data in endless_mode_runs_all]
        if endless_mode_runs_all
        else endless_mode_runs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"endless_mode_runs_all": endless_mode_runs_all},
    }
    return res


async def get_iap_products(
    request: Request,
    db: Session,
):

    query = db.query(models.IapProducts)

    iap_products_all = query.all()
    iap_products_all = (
        [new_data.to_dict() for new_data in iap_products_all]
        if iap_products_all
        else iap_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"iap_products_all": iap_products_all},
    }
    return res


async def get_player_theme_unlocks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerThemeUnlocks)
    query = query.filter(and_(models.PlayerThemeUnlocks.id == id))

    player_theme_unlocks_one = query.first()

    player_theme_unlocks_one = (
        (
            player_theme_unlocks_one.to_dict()
            if hasattr(player_theme_unlocks_one, "to_dict")
            else vars(player_theme_unlocks_one)
        )
        if player_theme_unlocks_one
        else player_theme_unlocks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_theme_unlocks_one": player_theme_unlocks_one},
    }
    return res


async def get_player_avatars(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerAvatars)

    player_avatars_all = query.all()
    player_avatars_all = (
        [new_data.to_dict() for new_data in player_avatars_all]
        if player_avatars_all
        else player_avatars_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatars_all": player_avatars_all},
    }
    return res


async def post_player_theme_unlocks(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerThemeUnlocks,
):
    profile_id: Union[int, float] = raw_data.profile_id
    theme_id: Union[int, float] = raw_data.theme_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "theme_id": theme_id,
        "profile_id": profile_id,
        "unlocked_at_dt": unlocked_at_dt,
    }
    new_player_theme_unlocks = models.PlayerThemeUnlocks(**record_to_be_added)
    db.add(new_player_theme_unlocks)
    db.commit()
    db.refresh(new_player_theme_unlocks)
    player_theme_unlocks_inserted_record = new_player_theme_unlocks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_theme_unlocks_inserted_record": player_theme_unlocks_inserted_record
        },
    }
    return res


async def get_player_avatars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerAvatars)
    query = query.filter(and_(models.PlayerAvatars.id == id))

    player_avatars_one = query.first()

    player_avatars_one = (
        (
            player_avatars_one.to_dict()
            if hasattr(player_avatars_one, "to_dict")
            else vars(player_avatars_one)
        )
        if player_avatars_one
        else player_avatars_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatars_one": player_avatars_one},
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


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_id: Union[int, float] = raw_data.avatar_id
    country_code: str = raw_data.country_code
    total_score: Union[int, float] = raw_data.total_score
    current_rank: str = raw_data.current_rank
    coins: Union[int, float] = raw_data.coins
    gems: Union[int, float] = raw_data.gems
    stars: Union[int, float] = raw_data.stars
    games_played: Union[int, float] = raw_data.games_played
    fastest_solve_ms: Union[int, float] = raw_data.fastest_solve_ms
    current_streak_days: Union[int, float] = raw_data.current_streak_days
    last_played_date: str = convert_to_datetime(raw_data.last_played_date)
    reminder_enabled: Union[int, float] = raw_data.reminder_enabled
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    is_premium: Union[int, float] = raw_data.is_premium
    adaptive_difficulty_factor: float = raw_data.adaptive_difficulty_factor
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "gems": gems,
        "coins": coins,
        "stars": stars,
        "user_id": user_id,
        "avatar_id": avatar_id,
        "is_premium": is_premium,
        "total_score": total_score,
        "country_code": country_code,
        "current_rank": current_rank,
        "display_name": display_name,
        "games_played": games_played,
        "created_at_dt": created_at_dt,
        "reminder_time": reminder_time,
        "updated_at_dt": updated_at_dt,
        "fastest_solve_ms": fastest_solve_ms,
        "last_played_date": last_played_date,
        "reminder_enabled": reminder_enabled,
        "current_streak_days": current_streak_days,
        "adaptive_difficulty_factor": adaptive_difficulty_factor,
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
    display_name: str = raw_data.display_name
    avatar_id: Union[int, float] = raw_data.avatar_id
    country_code: str = raw_data.country_code
    total_score: Union[int, float] = raw_data.total_score
    current_rank: str = raw_data.current_rank
    coins: Union[int, float] = raw_data.coins
    gems: Union[int, float] = raw_data.gems
    stars: Union[int, float] = raw_data.stars
    games_played: Union[int, float] = raw_data.games_played
    fastest_solve_ms: Union[int, float] = raw_data.fastest_solve_ms
    current_streak_days: Union[int, float] = raw_data.current_streak_days
    last_played_date: str = convert_to_datetime(raw_data.last_played_date)
    reminder_enabled: Union[int, float] = raw_data.reminder_enabled
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    is_premium: Union[int, float] = raw_data.is_premium
    adaptive_difficulty_factor: float = raw_data.adaptive_difficulty_factor
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "gems": gems,
            "coins": coins,
            "stars": stars,
            "user_id": user_id,
            "avatar_id": avatar_id,
            "is_premium": is_premium,
            "total_score": total_score,
            "country_code": country_code,
            "current_rank": current_rank,
            "display_name": display_name,
            "games_played": games_played,
            "created_at_dt": created_at_dt,
            "reminder_time": reminder_time,
            "updated_at_dt": updated_at_dt,
            "fastest_solve_ms": fastest_solve_ms,
            "last_played_date": last_played_date,
            "reminder_enabled": reminder_enabled,
            "current_streak_days": current_streak_days,
            "adaptive_difficulty_factor": adaptive_difficulty_factor,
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


async def get_iap_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IapProducts)
    query = query.filter(and_(models.IapProducts.id == id))

    iap_products_one = query.first()

    iap_products_one = (
        (
            iap_products_one.to_dict()
            if hasattr(iap_products_one, "to_dict")
            else vars(iap_products_one)
        )
        if iap_products_one
        else iap_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"iap_products_one": iap_products_one},
    }
    return res


async def post_iap_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostIapProducts,
):
    product_key: str = raw_data.product_key
    product_type: str = raw_data.product_type
    label: str = raw_data.label
    description: str = raw_data.description
    price_usd: float = raw_data.price_usd
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_gems: Union[int, float] = raw_data.reward_gems
    reward_hints: Union[int, float] = raw_data.reward_hints
    grants_premium: Union[int, float] = raw_data.grants_premium
    grants_remove_ads: Union[int, float] = raw_data.grants_remove_ads
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "price_usd": price_usd,
        "description": description,
        "product_key": product_key,
        "reward_gems": reward_gems,
        "product_type": product_type,
        "reward_coins": reward_coins,
        "reward_hints": reward_hints,
        "created_at_dt": created_at_dt,
        "grants_premium": grants_premium,
        "grants_remove_ads": grants_remove_ads,
    }
    new_iap_products = models.IapProducts(**record_to_be_added)
    db.add(new_iap_products)
    db.commit()
    db.refresh(new_iap_products)
    iap_products_inserted_record = new_iap_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"iap_products_inserted_record": iap_products_inserted_record},
    }
    return res


async def put_iap_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIapProductsId,
):
    id: str = raw_data.id
    product_key: str = raw_data.product_key
    product_type: str = raw_data.product_type
    label: str = raw_data.label
    description: str = raw_data.description
    price_usd: float = raw_data.price_usd
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_gems: Union[int, float] = raw_data.reward_gems
    reward_hints: Union[int, float] = raw_data.reward_hints
    grants_premium: Union[int, float] = raw_data.grants_premium
    grants_remove_ads: Union[int, float] = raw_data.grants_remove_ads
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.IapProducts)
    query = query.filter(and_(models.IapProducts.id == id))
    iap_products_edited_record = query.first()

    if iap_products_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "price_usd": price_usd,
            "description": description,
            "product_key": product_key,
            "reward_gems": reward_gems,
            "product_type": product_type,
            "reward_coins": reward_coins,
            "reward_hints": reward_hints,
            "created_at_dt": created_at_dt,
            "grants_premium": grants_premium,
            "grants_remove_ads": grants_remove_ads,
        }.items():
            setattr(iap_products_edited_record, key, value)

        db.commit()

        db.refresh(iap_products_edited_record)

        iap_products_edited_record = (
            iap_products_edited_record.to_dict()
            if hasattr(iap_products_edited_record, "to_dict")
            else vars(iap_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"iap_products_edited_record": iap_products_edited_record},
    }
    return res


async def delete_iap_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IapProducts)
    query = query.filter(and_(models.IapProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        iap_products_deleted = record_to_delete.to_dict()
    else:
        iap_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"iap_products_deleted": iap_products_deleted},
    }
    return res


async def get_endless_mode_runs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EndlessModeRuns)
    query = query.filter(and_(models.EndlessModeRuns.id == id))

    endless_mode_runs_one = query.first()

    endless_mode_runs_one = (
        (
            endless_mode_runs_one.to_dict()
            if hasattr(endless_mode_runs_one, "to_dict")
            else vars(endless_mode_runs_one)
        )
        if endless_mode_runs_one
        else endless_mode_runs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"endless_mode_runs_one": endless_mode_runs_one},
    }
    return res


async def post_endless_mode_runs(
    request: Request,
    db: Session,
    raw_data: schemas.PostEndlessModeRuns,
):
    profile_id: Union[int, float] = raw_data.profile_id
    puzzles_solved: Union[int, float] = raw_data.puzzles_solved
    total_score: Union[int, float] = raw_data.total_score
    final_difficulty_factor: float = raw_data.final_difficulty_factor
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "profile_id": profile_id,
        "ended_at_dt": ended_at_dt,
        "total_score": total_score,
        "started_at_dt": started_at_dt,
        "puzzles_solved": puzzles_solved,
        "final_difficulty_factor": final_difficulty_factor,
    }
    new_endless_mode_runs = models.EndlessModeRuns(**record_to_be_added)
    db.add(new_endless_mode_runs)
    db.commit()
    db.refresh(new_endless_mode_runs)
    endless_mode_runs_inserted_record = new_endless_mode_runs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "endless_mode_runs_inserted_record": endless_mode_runs_inserted_record
        },
    }
    return res


async def put_endless_mode_runs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEndlessModeRunsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    puzzles_solved: Union[int, float] = raw_data.puzzles_solved
    total_score: Union[int, float] = raw_data.total_score
    final_difficulty_factor: float = raw_data.final_difficulty_factor
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.EndlessModeRuns)
    query = query.filter(and_(models.EndlessModeRuns.id == id))
    endless_mode_runs_edited_record = query.first()

    if endless_mode_runs_edited_record:
        for key, value in {
            "id": id,
            "profile_id": profile_id,
            "ended_at_dt": ended_at_dt,
            "total_score": total_score,
            "started_at_dt": started_at_dt,
            "puzzles_solved": puzzles_solved,
            "final_difficulty_factor": final_difficulty_factor,
        }.items():
            setattr(endless_mode_runs_edited_record, key, value)

        db.commit()

        db.refresh(endless_mode_runs_edited_record)

        endless_mode_runs_edited_record = (
            endless_mode_runs_edited_record.to_dict()
            if hasattr(endless_mode_runs_edited_record, "to_dict")
            else vars(endless_mode_runs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"endless_mode_runs_edited_record": endless_mode_runs_edited_record},
    }
    return res


async def delete_endless_mode_runs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EndlessModeRuns)
    query = query.filter(and_(models.EndlessModeRuns.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        endless_mode_runs_deleted = record_to_delete.to_dict()
    else:
        endless_mode_runs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"endless_mode_runs_deleted": endless_mode_runs_deleted},
    }
    return res


async def put_player_theme_unlocks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerThemeUnlocksId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    theme_id: Union[int, float] = raw_data.theme_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.PlayerThemeUnlocks)
    query = query.filter(and_(models.PlayerThemeUnlocks.id == id))
    player_theme_unlocks_edited_record = query.first()

    if player_theme_unlocks_edited_record:
        for key, value in {
            "id": id,
            "theme_id": theme_id,
            "profile_id": profile_id,
            "unlocked_at_dt": unlocked_at_dt,
        }.items():
            setattr(player_theme_unlocks_edited_record, key, value)

        db.commit()

        db.refresh(player_theme_unlocks_edited_record)

        player_theme_unlocks_edited_record = (
            player_theme_unlocks_edited_record.to_dict()
            if hasattr(player_theme_unlocks_edited_record, "to_dict")
            else vars(player_theme_unlocks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_theme_unlocks_edited_record": player_theme_unlocks_edited_record
        },
    }
    return res


async def delete_player_theme_unlocks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerThemeUnlocks)
    query = query.filter(and_(models.PlayerThemeUnlocks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_theme_unlocks_deleted = record_to_delete.to_dict()
    else:
        player_theme_unlocks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_theme_unlocks_deleted": player_theme_unlocks_deleted},
    }
    return res


async def get_leaderboard_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardSnapshots)
    query = query.filter(and_(models.LeaderboardSnapshots.id == id))

    leaderboard_snapshots_one = query.first()

    leaderboard_snapshots_one = (
        (
            leaderboard_snapshots_one.to_dict()
            if hasattr(leaderboard_snapshots_one, "to_dict")
            else vars(leaderboard_snapshots_one)
        )
        if leaderboard_snapshots_one
        else leaderboard_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_snapshots_one": leaderboard_snapshots_one},
    }
    return res


async def get_level_records(
    request: Request,
    db: Session,
):

    query = db.query(models.LevelRecords)

    level_records_all = query.all()
    level_records_all = (
        [new_data.to_dict() for new_data in level_records_all]
        if level_records_all
        else level_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_records_all": level_records_all},
    }
    return res


async def get_level_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LevelRecords)
    query = query.filter(and_(models.LevelRecords.id == id))

    level_records_one = query.first()

    level_records_one = (
        (
            level_records_one.to_dict()
            if hasattr(level_records_one, "to_dict")
            else vars(level_records_one)
        )
        if level_records_one
        else level_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_records_one": level_records_one},
    }
    return res


async def post_leaderboard_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardSnapshots,
):
    profile_id: Union[int, float] = raw_data.profile_id
    display_name: str = raw_data.display_name
    country_code: str = raw_data.country_code
    total_score: Union[int, float] = raw_data.total_score
    fastest_solve_ms: Union[int, float] = raw_data.fastest_solve_ms
    current_rank: str = raw_data.current_rank
    global_rank_position: Union[int, float] = raw_data.global_rank_position
    snapshot_period: str = raw_data.snapshot_period
    snapshotted_at_dt: str = convert_to_datetime(raw_data.snapshotted_at_dt)

    record_to_be_added = {
        "profile_id": profile_id,
        "total_score": total_score,
        "country_code": country_code,
        "current_rank": current_rank,
        "display_name": display_name,
        "snapshot_period": snapshot_period,
        "fastest_solve_ms": fastest_solve_ms,
        "snapshotted_at_dt": snapshotted_at_dt,
        "global_rank_position": global_rank_position,
    }
    new_leaderboard_snapshots = models.LeaderboardSnapshots(**record_to_be_added)
    db.add(new_leaderboard_snapshots)
    db.commit()
    db.refresh(new_leaderboard_snapshots)
    leaderboard_snapshots_inserted_record = new_leaderboard_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_snapshots_inserted_record": leaderboard_snapshots_inserted_record
        },
    }
    return res


async def post_level_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostLevelRecords,
):
    profile_id: Union[int, float] = raw_data.profile_id
    level_id: Union[int, float] = raw_data.level_id
    best_score: Union[int, float] = raw_data.best_score
    best_time_ms: Union[int, float] = raw_data.best_time_ms
    stars_earned: Union[int, float] = raw_data.stars_earned
    mistakes_count: Union[int, float] = raw_data.mistakes_count
    hints_used: Union[int, float] = raw_data.hints_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "level_id": level_id,
        "best_score": best_score,
        "hints_used": hints_used,
        "profile_id": profile_id,
        "best_time_ms": best_time_ms,
        "stars_earned": stars_earned,
        "updated_at_dt": updated_at_dt,
        "mistakes_count": mistakes_count,
        "completed_at_dt": completed_at_dt,
    }
    new_level_records = models.LevelRecords(**record_to_be_added)
    db.add(new_level_records)
    db.commit()
    db.refresh(new_level_records)
    level_records_inserted_record = new_level_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_records_inserted_record": level_records_inserted_record},
    }
    return res


async def post_player_avatars(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerAvatars,
):
    asset_key: str = raw_data.asset_key
    label: str = raw_data.label
    is_premium: Union[int, float] = raw_data.is_premium
    unlock_cost_coins: Union[int, float] = raw_data.unlock_cost_coins
    unlock_cost_gems: Union[int, float] = raw_data.unlock_cost_gems
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "asset_key": asset_key,
        "is_premium": is_premium,
        "created_at_dt": created_at_dt,
        "unlock_cost_gems": unlock_cost_gems,
        "unlock_cost_coins": unlock_cost_coins,
    }
    new_player_avatars = models.PlayerAvatars(**record_to_be_added)
    db.add(new_player_avatars)
    db.commit()
    db.refresh(new_player_avatars)
    player_avatars_inserted_record = new_player_avatars.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatars_inserted_record": player_avatars_inserted_record},
    }
    return res


async def get_ad_events(
    request: Request,
    db: Session,
):

    query = db.query(models.AdEvents)

    ad_events_all = query.all()
    ad_events_all = (
        [new_data.to_dict() for new_data in ad_events_all]
        if ad_events_all
        else ad_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ad_events_all": ad_events_all},
    }
    return res


async def put_player_avatars_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerAvatarsId,
):
    id: str = raw_data.id
    asset_key: str = raw_data.asset_key
    label: str = raw_data.label
    is_premium: Union[int, float] = raw_data.is_premium
    unlock_cost_coins: Union[int, float] = raw_data.unlock_cost_coins
    unlock_cost_gems: Union[int, float] = raw_data.unlock_cost_gems
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PlayerAvatars)
    query = query.filter(and_(models.PlayerAvatars.id == id))
    player_avatars_edited_record = query.first()

    if player_avatars_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "asset_key": asset_key,
            "is_premium": is_premium,
            "created_at_dt": created_at_dt,
            "unlock_cost_gems": unlock_cost_gems,
            "unlock_cost_coins": unlock_cost_coins,
        }.items():
            setattr(player_avatars_edited_record, key, value)

        db.commit()

        db.refresh(player_avatars_edited_record)

        player_avatars_edited_record = (
            player_avatars_edited_record.to_dict()
            if hasattr(player_avatars_edited_record, "to_dict")
            else vars(player_avatars_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatars_edited_record": player_avatars_edited_record},
    }
    return res


async def get_ad_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdEvents)
    query = query.filter(and_(models.AdEvents.id == id))

    ad_events_one = query.first()

    ad_events_one = (
        (
            ad_events_one.to_dict()
            if hasattr(ad_events_one, "to_dict")
            else vars(ad_events_one)
        )
        if ad_events_one
        else ad_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ad_events_one": ad_events_one},
    }
    return res


async def post_ad_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdEvents,
):
    profile_id: Union[int, float] = raw_data.profile_id
    ad_type: str = raw_data.ad_type
    reward_type: str = raw_data.reward_type
    reward_amount: Union[int, float] = raw_data.reward_amount
    level_id: Union[int, float] = raw_data.level_id
    completed: Union[int, float] = raw_data.completed
    shown_at_dt: str = convert_to_datetime(raw_data.shown_at_dt)

    record_to_be_added = {
        "ad_type": ad_type,
        "level_id": level_id,
        "completed": completed,
        "profile_id": profile_id,
        "reward_type": reward_type,
        "shown_at_dt": shown_at_dt,
        "reward_amount": reward_amount,
    }
    new_ad_events = models.AdEvents(**record_to_be_added)
    db.add(new_ad_events)
    db.commit()
    db.refresh(new_ad_events)
    ad_events_inserted_record = new_ad_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ad_events_inserted_record": ad_events_inserted_record},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    profile_id: Union[int, float] = raw_data.profile_id
    achievement_definition_id: Union[int, float] = raw_data.achievement_definition_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "profile_id": profile_id,
        "unlocked_at_dt": unlocked_at_dt,
        "achievement_definition_id": achievement_definition_id,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
    }
    return res


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    achievement_definition_id: Union[int, float] = raw_data.achievement_definition_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "profile_id": profile_id,
            "unlocked_at_dt": unlocked_at_dt,
            "achievement_definition_id": achievement_definition_id,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
    }
    return res


async def put_leaderboard_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardSnapshotsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    display_name: str = raw_data.display_name
    country_code: str = raw_data.country_code
    total_score: Union[int, float] = raw_data.total_score
    fastest_solve_ms: Union[int, float] = raw_data.fastest_solve_ms
    current_rank: str = raw_data.current_rank
    global_rank_position: Union[int, float] = raw_data.global_rank_position
    snapshot_period: str = raw_data.snapshot_period
    snapshotted_at_dt: str = convert_to_datetime(raw_data.snapshotted_at_dt)

    query = db.query(models.LeaderboardSnapshots)
    query = query.filter(and_(models.LeaderboardSnapshots.id == id))
    leaderboard_snapshots_edited_record = query.first()

    if leaderboard_snapshots_edited_record:
        for key, value in {
            "id": id,
            "profile_id": profile_id,
            "total_score": total_score,
            "country_code": country_code,
            "current_rank": current_rank,
            "display_name": display_name,
            "snapshot_period": snapshot_period,
            "fastest_solve_ms": fastest_solve_ms,
            "snapshotted_at_dt": snapshotted_at_dt,
            "global_rank_position": global_rank_position,
        }.items():
            setattr(leaderboard_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_snapshots_edited_record)

        leaderboard_snapshots_edited_record = (
            leaderboard_snapshots_edited_record.to_dict()
            if hasattr(leaderboard_snapshots_edited_record, "to_dict")
            else vars(leaderboard_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_snapshots_edited_record": leaderboard_snapshots_edited_record
        },
    }
    return res


async def delete_leaderboard_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardSnapshots)
    query = query.filter(and_(models.LeaderboardSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_snapshots_deleted = record_to_delete.to_dict()
    else:
        leaderboard_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_snapshots_deleted": leaderboard_snapshots_deleted},
    }
    return res


async def put_level_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLevelRecordsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    level_id: Union[int, float] = raw_data.level_id
    best_score: Union[int, float] = raw_data.best_score
    best_time_ms: Union[int, float] = raw_data.best_time_ms
    stars_earned: Union[int, float] = raw_data.stars_earned
    mistakes_count: Union[int, float] = raw_data.mistakes_count
    hints_used: Union[int, float] = raw_data.hints_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LevelRecords)
    query = query.filter(and_(models.LevelRecords.id == id))
    level_records_edited_record = query.first()

    if level_records_edited_record:
        for key, value in {
            "id": id,
            "level_id": level_id,
            "best_score": best_score,
            "hints_used": hints_used,
            "profile_id": profile_id,
            "best_time_ms": best_time_ms,
            "stars_earned": stars_earned,
            "updated_at_dt": updated_at_dt,
            "mistakes_count": mistakes_count,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(level_records_edited_record, key, value)

        db.commit()

        db.refresh(level_records_edited_record)

        level_records_edited_record = (
            level_records_edited_record.to_dict()
            if hasattr(level_records_edited_record, "to_dict")
            else vars(level_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_records_edited_record": level_records_edited_record},
    }
    return res


async def delete_level_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LevelRecords)
    query = query.filter(and_(models.LevelRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        level_records_deleted = record_to_delete.to_dict()
    else:
        level_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_records_deleted": level_records_deleted},
    }
    return res


async def delete_player_avatars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerAvatars)
    query = query.filter(and_(models.PlayerAvatars.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_avatars_deleted = record_to_delete.to_dict()
    else:
        player_avatars_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatars_deleted": player_avatars_deleted},
    }
    return res


async def get_player_purchases(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerPurchases)

    player_purchases_all = query.all()
    player_purchases_all = (
        [new_data.to_dict() for new_data in player_purchases_all]
        if player_purchases_all
        else player_purchases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_all": player_purchases_all},
    }
    return res


async def put_ad_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdEventsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    ad_type: str = raw_data.ad_type
    reward_type: str = raw_data.reward_type
    reward_amount: Union[int, float] = raw_data.reward_amount
    level_id: Union[int, float] = raw_data.level_id
    completed: Union[int, float] = raw_data.completed
    shown_at_dt: str = convert_to_datetime(raw_data.shown_at_dt)

    query = db.query(models.AdEvents)
    query = query.filter(and_(models.AdEvents.id == id))
    ad_events_edited_record = query.first()

    if ad_events_edited_record:
        for key, value in {
            "id": id,
            "ad_type": ad_type,
            "level_id": level_id,
            "completed": completed,
            "profile_id": profile_id,
            "reward_type": reward_type,
            "shown_at_dt": shown_at_dt,
            "reward_amount": reward_amount,
        }.items():
            setattr(ad_events_edited_record, key, value)

        db.commit()

        db.refresh(ad_events_edited_record)

        ad_events_edited_record = (
            ad_events_edited_record.to_dict()
            if hasattr(ad_events_edited_record, "to_dict")
            else vars(ad_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ad_events_edited_record": ad_events_edited_record},
    }
    return res


async def get_player_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPurchases)
    query = query.filter(and_(models.PlayerPurchases.id == id))

    player_purchases_one = query.first()

    player_purchases_one = (
        (
            player_purchases_one.to_dict()
            if hasattr(player_purchases_one, "to_dict")
            else vars(player_purchases_one)
        )
        if player_purchases_one
        else player_purchases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_one": player_purchases_one},
    }
    return res


async def post_player_purchases(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerPurchases,
):
    profile_id: Union[int, float] = raw_data.profile_id
    iap_product_id: Union[int, float] = raw_data.iap_product_id
    transaction_id: str = raw_data.transaction_id
    amount_usd: float = raw_data.amount_usd
    status: str = raw_data.status
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)

    record_to_be_added = {
        "status": status,
        "amount_usd": amount_usd,
        "profile_id": profile_id,
        "iap_product_id": iap_product_id,
        "transaction_id": transaction_id,
        "purchased_at_dt": purchased_at_dt,
    }
    new_player_purchases = models.PlayerPurchases(**record_to_be_added)
    db.add(new_player_purchases)
    db.commit()
    db.refresh(new_player_purchases)
    player_purchases_inserted_record = new_player_purchases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_inserted_record": player_purchases_inserted_record},
    }
    return res


async def delete_ad_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdEvents)
    query = query.filter(and_(models.AdEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ad_events_deleted = record_to_delete.to_dict()
    else:
        ad_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ad_events_deleted": ad_events_deleted},
    }
    return res


async def put_player_purchases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerPurchasesId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    iap_product_id: Union[int, float] = raw_data.iap_product_id
    transaction_id: str = raw_data.transaction_id
    amount_usd: float = raw_data.amount_usd
    status: str = raw_data.status
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)

    query = db.query(models.PlayerPurchases)
    query = query.filter(and_(models.PlayerPurchases.id == id))
    player_purchases_edited_record = query.first()

    if player_purchases_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "amount_usd": amount_usd,
            "profile_id": profile_id,
            "iap_product_id": iap_product_id,
            "transaction_id": transaction_id,
            "purchased_at_dt": purchased_at_dt,
        }.items():
            setattr(player_purchases_edited_record, key, value)

        db.commit()

        db.refresh(player_purchases_edited_record)

        player_purchases_edited_record = (
            player_purchases_edited_record.to_dict()
            if hasattr(player_purchases_edited_record, "to_dict")
            else vars(player_purchases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_edited_record": player_purchases_edited_record},
    }
    return res


async def delete_player_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPurchases)
    query = query.filter(and_(models.PlayerPurchases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_purchases_deleted = record_to_delete.to_dict()
    else:
        player_purchases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_deleted": player_purchases_deleted},
    }
    return res


async def get_player_avatar_unlocks(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerAvatarUnlocks)

    player_avatar_unlocks_all = query.all()
    player_avatar_unlocks_all = (
        [new_data.to_dict() for new_data in player_avatar_unlocks_all]
        if player_avatar_unlocks_all
        else player_avatar_unlocks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatar_unlocks_all": player_avatar_unlocks_all},
    }
    return res


async def get_player_avatar_unlocks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerAvatarUnlocks)
    query = query.filter(and_(models.PlayerAvatarUnlocks.id == id))

    player_avatar_unlocks_one = query.first()

    player_avatar_unlocks_one = (
        (
            player_avatar_unlocks_one.to_dict()
            if hasattr(player_avatar_unlocks_one, "to_dict")
            else vars(player_avatar_unlocks_one)
        )
        if player_avatar_unlocks_one
        else player_avatar_unlocks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatar_unlocks_one": player_avatar_unlocks_one},
    }
    return res


async def get_game_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.GameSessions)

    game_sessions_all = query.all()
    game_sessions_all = (
        [new_data.to_dict() for new_data in game_sessions_all]
        if game_sessions_all
        else game_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_all": game_sessions_all},
    }
    return res


async def post_player_avatar_unlocks(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerAvatarUnlocks,
):
    profile_id: Union[int, float] = raw_data.profile_id
    avatar_id: Union[int, float] = raw_data.avatar_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "avatar_id": avatar_id,
        "profile_id": profile_id,
        "unlocked_at_dt": unlocked_at_dt,
    }
    new_player_avatar_unlocks = models.PlayerAvatarUnlocks(**record_to_be_added)
    db.add(new_player_avatar_unlocks)
    db.commit()
    db.refresh(new_player_avatar_unlocks)
    player_avatar_unlocks_inserted_record = new_player_avatar_unlocks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_avatar_unlocks_inserted_record": player_avatar_unlocks_inserted_record
        },
    }
    return res


async def put_player_avatar_unlocks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerAvatarUnlocksId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    avatar_id: Union[int, float] = raw_data.avatar_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.PlayerAvatarUnlocks)
    query = query.filter(and_(models.PlayerAvatarUnlocks.id == id))
    player_avatar_unlocks_edited_record = query.first()

    if player_avatar_unlocks_edited_record:
        for key, value in {
            "id": id,
            "avatar_id": avatar_id,
            "profile_id": profile_id,
            "unlocked_at_dt": unlocked_at_dt,
        }.items():
            setattr(player_avatar_unlocks_edited_record, key, value)

        db.commit()

        db.refresh(player_avatar_unlocks_edited_record)

        player_avatar_unlocks_edited_record = (
            player_avatar_unlocks_edited_record.to_dict()
            if hasattr(player_avatar_unlocks_edited_record, "to_dict")
            else vars(player_avatar_unlocks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_avatar_unlocks_edited_record": player_avatar_unlocks_edited_record
        },
    }
    return res


async def delete_player_avatar_unlocks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerAvatarUnlocks)
    query = query.filter(and_(models.PlayerAvatarUnlocks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_avatar_unlocks_deleted = record_to_delete.to_dict()
    else:
        player_avatar_unlocks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_avatar_unlocks_deleted": player_avatar_unlocks_deleted},
    }
    return res


async def get_player_daily_reward_claims(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerDailyRewardClaims)

    player_daily_reward_claims_all = query.all()
    player_daily_reward_claims_all = (
        [new_data.to_dict() for new_data in player_daily_reward_claims_all]
        if player_daily_reward_claims_all
        else player_daily_reward_claims_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_daily_reward_claims_all": player_daily_reward_claims_all},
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


async def get_player_daily_reward_claims_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerDailyRewardClaims)
    query = query.filter(and_(models.PlayerDailyRewardClaims.id == id))

    player_daily_reward_claims_one = query.first()

    player_daily_reward_claims_one = (
        (
            player_daily_reward_claims_one.to_dict()
            if hasattr(player_daily_reward_claims_one, "to_dict")
            else vars(player_daily_reward_claims_one)
        )
        if player_daily_reward_claims_one
        else player_daily_reward_claims_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_daily_reward_claims_one": player_daily_reward_claims_one},
    }
    return res


async def post_player_daily_reward_claims(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerDailyRewardClaims,
):
    profile_id: Union[int, float] = raw_data.profile_id
    daily_reward_id: Union[int, float] = raw_data.daily_reward_id
    day_number: Union[int, float] = raw_data.day_number
    claimed_at_dt: str = convert_to_datetime(raw_data.claimed_at_dt)

    record_to_be_added = {
        "day_number": day_number,
        "profile_id": profile_id,
        "claimed_at_dt": claimed_at_dt,
        "daily_reward_id": daily_reward_id,
    }
    new_player_daily_reward_claims = models.PlayerDailyRewardClaims(
        **record_to_be_added
    )
    db.add(new_player_daily_reward_claims)
    db.commit()
    db.refresh(new_player_daily_reward_claims)
    player_daily_reward_claims_inserted_record = (
        new_player_daily_reward_claims.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_daily_reward_claims_inserted_record": player_daily_reward_claims_inserted_record
        },
    }
    return res


async def put_player_daily_reward_claims_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerDailyRewardClaimsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    daily_reward_id: Union[int, float] = raw_data.daily_reward_id
    day_number: Union[int, float] = raw_data.day_number
    claimed_at_dt: str = convert_to_datetime(raw_data.claimed_at_dt)

    query = db.query(models.PlayerDailyRewardClaims)
    query = query.filter(and_(models.PlayerDailyRewardClaims.id == id))
    player_daily_reward_claims_edited_record = query.first()

    if player_daily_reward_claims_edited_record:
        for key, value in {
            "id": id,
            "day_number": day_number,
            "profile_id": profile_id,
            "claimed_at_dt": claimed_at_dt,
            "daily_reward_id": daily_reward_id,
        }.items():
            setattr(player_daily_reward_claims_edited_record, key, value)

        db.commit()

        db.refresh(player_daily_reward_claims_edited_record)

        player_daily_reward_claims_edited_record = (
            player_daily_reward_claims_edited_record.to_dict()
            if hasattr(player_daily_reward_claims_edited_record, "to_dict")
            else vars(player_daily_reward_claims_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_daily_reward_claims_edited_record": player_daily_reward_claims_edited_record
        },
    }
    return res


async def delete_player_daily_reward_claims_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerDailyRewardClaims)
    query = query.filter(and_(models.PlayerDailyRewardClaims.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_daily_reward_claims_deleted = record_to_delete.to_dict()
    else:
        player_daily_reward_claims_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_daily_reward_claims_deleted": player_daily_reward_claims_deleted
        },
    }
    return res


async def get_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    game_sessions_one = query.first()

    game_sessions_one = (
        (
            game_sessions_one.to_dict()
            if hasattr(game_sessions_one, "to_dict")
            else vars(game_sessions_one)
        )
        if game_sessions_one
        else game_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_one": game_sessions_one},
    }
    return res


async def get_themes(
    request: Request,
    db: Session,
):

    query = db.query(models.Themes)

    themes_all = query.all()
    themes_all = (
        [new_data.to_dict() for new_data in themes_all] if themes_all else themes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"themes_all": themes_all},
    }
    return res


async def get_themes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Themes)
    query = query.filter(and_(models.Themes.id == id))

    themes_one = query.first()

    themes_one = (
        (themes_one.to_dict() if hasattr(themes_one, "to_dict") else vars(themes_one))
        if themes_one
        else themes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"themes_one": themes_one},
    }
    return res


async def post_game_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameSessions,
):
    profile_id: Union[int, float] = raw_data.profile_id
    level_id: Union[int, float] = raw_data.level_id
    mode_type: str = raw_data.mode_type
    score: Union[int, float] = raw_data.score
    base_score: Union[int, float] = raw_data.base_score
    time_bonus: Union[int, float] = raw_data.time_bonus
    accuracy_bonus: Union[int, float] = raw_data.accuracy_bonus
    combo_bonus: Union[int, float] = raw_data.combo_bonus
    time_taken_ms: Union[int, float] = raw_data.time_taken_ms
    mistakes_count: Union[int, float] = raw_data.mistakes_count
    hints_used: Union[int, float] = raw_data.hints_used
    combo_streak: Union[int, float] = raw_data.combo_streak
    outcome: str = raw_data.outcome
    coins_earned: Union[int, float] = raw_data.coins_earned
    gems_earned: Union[int, float] = raw_data.gems_earned
    stars_earned: Union[int, float] = raw_data.stars_earned
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    record_to_be_added = {
        "score": score,
        "outcome": outcome,
        "level_id": level_id,
        "mode_type": mode_type,
        "base_score": base_score,
        "hints_used": hints_used,
        "profile_id": profile_id,
        "time_bonus": time_bonus,
        "combo_bonus": combo_bonus,
        "gems_earned": gems_earned,
        "coins_earned": coins_earned,
        "combo_streak": combo_streak,
        "played_at_dt": played_at_dt,
        "stars_earned": stars_earned,
        "time_taken_ms": time_taken_ms,
        "accuracy_bonus": accuracy_bonus,
        "mistakes_count": mistakes_count,
    }
    new_game_sessions = models.GameSessions(**record_to_be_added)
    db.add(new_game_sessions)
    db.commit()
    db.refresh(new_game_sessions)
    game_sessions_inserted_record = new_game_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_inserted_record": game_sessions_inserted_record},
    }
    return res


async def get_daily_rewards(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyRewards)

    daily_rewards_all = query.all()
    daily_rewards_all = (
        [new_data.to_dict() for new_data in daily_rewards_all]
        if daily_rewards_all
        else daily_rewards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_rewards_all": daily_rewards_all},
    }
    return res


async def get_daily_rewards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyRewards)
    query = query.filter(and_(models.DailyRewards.id == id))

    daily_rewards_one = query.first()

    daily_rewards_one = (
        (
            daily_rewards_one.to_dict()
            if hasattr(daily_rewards_one, "to_dict")
            else vars(daily_rewards_one)
        )
        if daily_rewards_one
        else daily_rewards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_rewards_one": daily_rewards_one},
    }
    return res


async def post_daily_rewards(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyRewards,
):
    day_number: Union[int, float] = raw_data.day_number
    reward_type: str = raw_data.reward_type
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_gems: Union[int, float] = raw_data.reward_gems
    reward_hints: Union[int, float] = raw_data.reward_hints
    reward_label: str = raw_data.reward_label
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "day_number": day_number,
        "reward_gems": reward_gems,
        "reward_type": reward_type,
        "reward_coins": reward_coins,
        "reward_hints": reward_hints,
        "reward_label": reward_label,
        "created_at_dt": created_at_dt,
    }
    new_daily_rewards = models.DailyRewards(**record_to_be_added)
    db.add(new_daily_rewards)
    db.commit()
    db.refresh(new_daily_rewards)
    daily_rewards_inserted_record = new_daily_rewards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_rewards_inserted_record": daily_rewards_inserted_record},
    }
    return res


async def put_daily_rewards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyRewardsId,
):
    id: str = raw_data.id
    day_number: Union[int, float] = raw_data.day_number
    reward_type: str = raw_data.reward_type
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_gems: Union[int, float] = raw_data.reward_gems
    reward_hints: Union[int, float] = raw_data.reward_hints
    reward_label: str = raw_data.reward_label
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyRewards)
    query = query.filter(and_(models.DailyRewards.id == id))
    daily_rewards_edited_record = query.first()

    if daily_rewards_edited_record:
        for key, value in {
            "id": id,
            "day_number": day_number,
            "reward_gems": reward_gems,
            "reward_type": reward_type,
            "reward_coins": reward_coins,
            "reward_hints": reward_hints,
            "reward_label": reward_label,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(daily_rewards_edited_record, key, value)

        db.commit()

        db.refresh(daily_rewards_edited_record)

        daily_rewards_edited_record = (
            daily_rewards_edited_record.to_dict()
            if hasattr(daily_rewards_edited_record, "to_dict")
            else vars(daily_rewards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_rewards_edited_record": daily_rewards_edited_record},
    }
    return res


async def delete_daily_rewards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyRewards)
    query = query.filter(and_(models.DailyRewards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_rewards_deleted = record_to_delete.to_dict()
    else:
        daily_rewards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_rewards_deleted": daily_rewards_deleted},
    }
    return res


async def put_game_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameSessionsId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    level_id: Union[int, float] = raw_data.level_id
    mode_type: str = raw_data.mode_type
    score: Union[int, float] = raw_data.score
    base_score: Union[int, float] = raw_data.base_score
    time_bonus: Union[int, float] = raw_data.time_bonus
    accuracy_bonus: Union[int, float] = raw_data.accuracy_bonus
    combo_bonus: Union[int, float] = raw_data.combo_bonus
    time_taken_ms: Union[int, float] = raw_data.time_taken_ms
    mistakes_count: Union[int, float] = raw_data.mistakes_count
    hints_used: Union[int, float] = raw_data.hints_used
    combo_streak: Union[int, float] = raw_data.combo_streak
    outcome: str = raw_data.outcome
    coins_earned: Union[int, float] = raw_data.coins_earned
    gems_earned: Union[int, float] = raw_data.gems_earned
    stars_earned: Union[int, float] = raw_data.stars_earned
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))
    game_sessions_edited_record = query.first()

    if game_sessions_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "outcome": outcome,
            "level_id": level_id,
            "mode_type": mode_type,
            "base_score": base_score,
            "hints_used": hints_used,
            "profile_id": profile_id,
            "time_bonus": time_bonus,
            "combo_bonus": combo_bonus,
            "gems_earned": gems_earned,
            "coins_earned": coins_earned,
            "combo_streak": combo_streak,
            "played_at_dt": played_at_dt,
            "stars_earned": stars_earned,
            "time_taken_ms": time_taken_ms,
            "accuracy_bonus": accuracy_bonus,
            "mistakes_count": mistakes_count,
        }.items():
            setattr(game_sessions_edited_record, key, value)

        db.commit()

        db.refresh(game_sessions_edited_record)

        game_sessions_edited_record = (
            game_sessions_edited_record.to_dict()
            if hasattr(game_sessions_edited_record, "to_dict")
            else vars(game_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_edited_record": game_sessions_edited_record},
    }
    return res


async def delete_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_sessions_deleted = record_to_delete.to_dict()
    else:
        game_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_deleted": game_sessions_deleted},
    }
    return res


async def post_themes(
    request: Request,
    db: Session,
    raw_data: schemas.PostThemes,
):
    key: str = raw_data.key
    label: str = raw_data.label
    is_premium: Union[int, float] = raw_data.is_premium
    unlock_cost_coins: Union[int, float] = raw_data.unlock_cost_coins
    unlock_cost_gems: Union[int, float] = raw_data.unlock_cost_gems
    primary_color_hex: str = raw_data.primary_color_hex
    accent_color_hex: str = raw_data.accent_color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "key": key,
        "label": label,
        "is_premium": is_premium,
        "created_at_dt": created_at_dt,
        "accent_color_hex": accent_color_hex,
        "unlock_cost_gems": unlock_cost_gems,
        "primary_color_hex": primary_color_hex,
        "unlock_cost_coins": unlock_cost_coins,
    }
    new_themes = models.Themes(**record_to_be_added)
    db.add(new_themes)
    db.commit()
    db.refresh(new_themes)
    themes_inserted_record = new_themes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"themes_inserted_record": themes_inserted_record},
    }
    return res


async def get_player_power_up_inventory(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerPowerUpInventory)

    player_power_up_inventory_all = query.all()
    player_power_up_inventory_all = (
        [new_data.to_dict() for new_data in player_power_up_inventory_all]
        if player_power_up_inventory_all
        else player_power_up_inventory_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_power_up_inventory_all": player_power_up_inventory_all},
    }
    return res


async def put_themes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutThemesId,
):
    id: str = raw_data.id
    key: str = raw_data.key
    label: str = raw_data.label
    is_premium: Union[int, float] = raw_data.is_premium
    unlock_cost_coins: Union[int, float] = raw_data.unlock_cost_coins
    unlock_cost_gems: Union[int, float] = raw_data.unlock_cost_gems
    primary_color_hex: str = raw_data.primary_color_hex
    accent_color_hex: str = raw_data.accent_color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Themes)
    query = query.filter(and_(models.Themes.id == id))
    themes_edited_record = query.first()

    if themes_edited_record:
        for key, value in {
            "id": id,
            "key": key,
            "label": label,
            "is_premium": is_premium,
            "created_at_dt": created_at_dt,
            "accent_color_hex": accent_color_hex,
            "unlock_cost_gems": unlock_cost_gems,
            "primary_color_hex": primary_color_hex,
            "unlock_cost_coins": unlock_cost_coins,
        }.items():
            setattr(themes_edited_record, key, value)

        db.commit()

        db.refresh(themes_edited_record)

        themes_edited_record = (
            themes_edited_record.to_dict()
            if hasattr(themes_edited_record, "to_dict")
            else vars(themes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"themes_edited_record": themes_edited_record},
    }
    return res


async def delete_themes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Themes)
    query = query.filter(and_(models.Themes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        themes_deleted = record_to_delete.to_dict()
    else:
        themes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"themes_deleted": themes_deleted},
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


async def get_player_power_up_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPowerUpInventory)
    query = query.filter(and_(models.PlayerPowerUpInventory.id == id))

    player_power_up_inventory_one = query.first()

    player_power_up_inventory_one = (
        (
            player_power_up_inventory_one.to_dict()
            if hasattr(player_power_up_inventory_one, "to_dict")
            else vars(player_power_up_inventory_one)
        )
        if player_power_up_inventory_one
        else player_power_up_inventory_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_power_up_inventory_one": player_power_up_inventory_one},
    }
    return res


async def post_player_power_up_inventory(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerPowerUpInventory,
):
    profile_id: Union[int, float] = raw_data.profile_id
    power_up_id: Union[int, float] = raw_data.power_up_id
    quantity: Union[int, float] = raw_data.quantity
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "quantity": quantity,
        "profile_id": profile_id,
        "power_up_id": power_up_id,
        "updated_at_dt": updated_at_dt,
    }
    new_player_power_up_inventory = models.PlayerPowerUpInventory(**record_to_be_added)
    db.add(new_player_power_up_inventory)
    db.commit()
    db.refresh(new_player_power_up_inventory)
    player_power_up_inventory_inserted_record = new_player_power_up_inventory.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_power_up_inventory_inserted_record": player_power_up_inventory_inserted_record
        },
    }
    return res


async def put_player_power_up_inventory_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerPowerUpInventoryId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    power_up_id: Union[int, float] = raw_data.power_up_id
    quantity: Union[int, float] = raw_data.quantity
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerPowerUpInventory)
    query = query.filter(and_(models.PlayerPowerUpInventory.id == id))
    player_power_up_inventory_edited_record = query.first()

    if player_power_up_inventory_edited_record:
        for key, value in {
            "id": id,
            "quantity": quantity,
            "profile_id": profile_id,
            "power_up_id": power_up_id,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(player_power_up_inventory_edited_record, key, value)

        db.commit()

        db.refresh(player_power_up_inventory_edited_record)

        player_power_up_inventory_edited_record = (
            player_power_up_inventory_edited_record.to_dict()
            if hasattr(player_power_up_inventory_edited_record, "to_dict")
            else vars(player_power_up_inventory_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_power_up_inventory_edited_record": player_power_up_inventory_edited_record
        },
    }
    return res


async def delete_player_power_up_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPowerUpInventory)
    query = query.filter(and_(models.PlayerPowerUpInventory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_power_up_inventory_deleted = record_to_delete.to_dict()
    else:
        player_power_up_inventory_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_power_up_inventory_deleted": player_power_up_inventory_deleted
        },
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

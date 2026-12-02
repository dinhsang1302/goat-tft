#!/usr/bin/env python3
"""Validate supplied TFT board arithmetic, not patch truth or meta strength."""
import json
import sys
from collections import Counter, defaultdict


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def validate(board):
    errors = []
    if not isinstance(board, dict):
        return {"valid": False, "errors": ["Board must be an object"]}
    patch = board.get("patch")
    if not isinstance(patch, str) or not patch.strip() or patch != board.get("rules_patch"):
        errors.append("patch and rules_patch must match and be nonempty")
    level, bonus = board.get("level"), board.get("capacity_bonus", 0)
    if not integer(level, 1) or not integer(bonus):
        errors.append("level must be positive and capacity_bonus nonnegative integers")
    capacity = level + bonus if integer(level, 1) and integer(bonus) else 0
    rules = board.get("rules")
    if not isinstance(rules, dict) or not rules:
        errors.append("Provide current-patch trait rules")
        rules = {}
    for trait, rule in rules.items():
        if not isinstance(rule, dict):
            errors.append(f"{trait}: rule must be an object")
            continue
        points = rule.get("breakpoints")
        if rule.get("mode") not in ("units", "stars"):
            errors.append(f"{trait}: unsupported counting mode")
        if (not isinstance(points, list) or not points
                or not all(integer(p, 1) for p in points)
                or points != sorted(set(points))):
            errors.append(f"{trait}: breakpoints must be sorted unique positive integers")
    maps = {}
    for key in ("expected_emblems", "trait_bonus", "targets"):
        value = board.get(key, {})
        if not isinstance(value, dict):
            errors.append(f"{key} must be an object")
            value = {}
        maps[key] = value
        for trait, amount in value.items():
            if trait not in rules or not integer(amount):
                errors.append(f"{key}.{trait}: unknown trait or invalid amount")
    units = board.get("units")
    if not isinstance(units, list) or not units:
        errors.append("units must be a nonempty list")
        units = []
    used, emblems = 0, Counter()
    holders = []
    contributions = defaultdict(dict)
    identities = {}
    for index, unit in enumerate(units):
        if not isinstance(unit, dict):
            errors.append(f"units[{index}]: must be an object")
            continue
        uid = unit.get("id")
        label = unit.get("name") or uid or f"units[{index}]"
        if not isinstance(uid, str) or not uid:
            errors.append(f"{label}: missing champion id")
            uid = f"invalid-{index}"
        stars, slots = unit.get("stars"), unit.get("slots", 1)
        if not integer(stars, 1):
            errors.append(f"{label}: stars must be a positive integer")
            stars = 1
        if not integer(slots, 1):
            errors.append(f"{label}: slots must be a positive integer")
            slots = 1
        used += slots
        if unit.get("unlocked") is not True:
            errors.append(f"{label}: unlock/availability not confirmed")
        traits = unit.get("traits")
        if not isinstance(traits, list) or not all(isinstance(t, str) for t in traits):
            errors.append(f"{label}: traits must be a list of trait IDs")
            traits = []
        if len(traits) != len(set(traits)):
            errors.append(f"{label}: duplicate native trait")
        if uid in identities and identities[uid] != set(traits):
            errors.append(f"{label}: duplicate champion has conflicting native traits")
        identities[uid] = set(traits)
        items = unit.get("items", [])
        if not isinstance(items, list):
            errors.append(f"{label}: items must be a list")
            items = []
        if len(items) > 3:
            errors.append(f"{label}: more than three items including emblems")
        added = set()
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"]:
                errors.append(f"{label}: item needs a name")
                continue
            trait = item.get("emblem_trait")
            if trait is None:
                continue
            if not isinstance(trait, str):
                errors.append(f"{label}: emblem_trait must be a trait ID")
                continue
            emblems[trait] += 1
            holders.append({"unit": label, "trait": trait, "items_used": len(items)})
            if trait in traits or trait in added:
                errors.append(f"{label}: redundant emblem for {trait}; cannot double count")
            added.add(trait)
        for trait in set(traits) | added:
            rule = rules.get(trait)
            if not isinstance(rule, dict):
                errors.append(f"{label}: no rules for {trait}")
                continue
            amount = stars if rule.get("mode") == "stars" else 1
            origin = "natural" if trait in traits else "emblem"
            prev = contributions[trait].get(uid)
            if prev is None or amount > prev["count"] or (amount == prev["count"] and origin == "natural"):
                contributions[trait][uid] = {"count": amount, "origin": origin}
    if used > capacity:
        errors.append(f"Board uses {used} slots, capacity is {capacity}")
    if dict(emblems) != {t: n for t, n in maps["expected_emblems"].items() if n}:
        errors.append("Equipped emblems do not match expected_emblems exactly")
    totals = {}
    for trait, rule in rules.items():
        if not isinstance(rule, dict):
            continue
        parts = contributions[trait].values()
        natural = sum(p["count"] for p in parts if p["origin"] == "natural")
        emblem = sum(p["count"] for p in parts if p["origin"] == "emblem")
        extra = maps["trait_bonus"].get(trait, 0)
        extra = extra if integer(extra) else 0
        count = natural + emblem + extra
        points = rule.get("breakpoints", [])
        points = [p for p in points if integer(p, 1)] if isinstance(points, list) else []
        active = max((p for p in points if p <= count), default=0)
        target = maps["targets"].get(trait)
        if target is not None and (target not in points or count < target):
            errors.append(f"{trait}: target {target} is not an achieved legal breakpoint (count {count})")
        totals[trait] = {"natural": natural, "emblem": emblem, "bonus": extra,
                         "count": count, "active_breakpoint": active, "target": target}
    return {"valid": not errors, "patch": patch, "slots_used": used, "capacity": capacity,
            "emblem_holders": holders, "traits": totals, "errors": errors,
            "scope": "Arithmetic only; verify patch, roster, unlocks, rules and tier from live sources."}


def main():
    if len(sys.argv) != 2:
        print("Usage: validate_board.py board.json|-", file=sys.stderr)
        return 2
    try:
        if sys.argv[1] == "-":
            board = json.load(sys.stdin)
        else:
            with open(sys.argv[1], encoding="utf-8") as handle:
                board = json.load(handle)
        result = validate(board)
    except (OSError, ValueError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())

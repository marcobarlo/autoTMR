# Component Design: token-validator/parser

## Purpose

Decode JWT-like tokens without verifying signature (verification is downstream).

## Internal structure

1. Split on `.`
2. Base64url-decode header and payload segments
3. JSON-parse decoded bytes

## Interface contract

Must match spec.md: input `token`, outputs `header`, `payload`, `valid`, `error`.

## Design decisions

| Decision | Choice | Alternatives |
|----------|--------|--------------|
| Split strategy | Character scan | Regex split |
| JSON parse | Standard library | Third-party parser |

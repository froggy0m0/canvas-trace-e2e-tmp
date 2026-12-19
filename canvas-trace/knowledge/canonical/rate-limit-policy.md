---
type: Canonical
title: 요금제별 요청 제한과 긴급 점검 정책
description: 요금제별 분당 요청 한도, 긴급 점검 중 접근 제어, 공개 평가 API 및 응답 형식을 정의한다.
tags: [요청 제한, 운영 정책]
---

## 공개 API와 입출력 규약

요금제별 요청 허용 여부와 긴급 점검 중 접근 제어는 `evaluate_rate_limit(plan, current_count, window_remaining_seconds, *, role='user', maintenance_mode=False)`로 판단한다.

반환 사전에 포함되는 항목은 다음과 같다.

- **allowed:** 요청 허용 여부 (`bool`)
- **status_code:** HTTP 상태 코드 (`200`, `429`, `503`)
- **retry_after_seconds:** 재시도 대기 시간(초)
- **audit_required:** 감사 필요 여부 (`bool`)

알 수 없는 요금제가 입력되면 점검 여부(`maintenance_mode`)와 역할(`role`)에 관계없이 `ValueError`를 발생시킨다.

근거 · [2026-12-19_rate-limit.md](../canvases/2026-12-19_rate-limit.md) (요구사항과 작업 범위, REASONS 3·응답과 재시도 기준)

## 요금제별 분당 유효 한도

정상 모드에서는 현재 요청 수(`current_count`)가 요금제의 분당 유효 한도보다 작거나 무제한 요금제일 때 요청을 허용한다.

요금제별 분당 유효 한도는 다음과 같다.

- **free:** 기본 한도 30, 버스트 없음 (유효 한도 30)
- **pro:** 기본 한도 600에 20% 버스트를 더하고 소수점을 버림 (유효 한도 720)
- **enterprise:** 무제한

근거 · [2026-12-19_rate-limit.md](../canvases/2026-12-19_rate-limit.md) (REASONS 1·요금제별 분당 유효 한도)

## 긴급 점검과 관리자 접근

운영 모드와 역할에 따른 요청 처리 기준은 다음과 같다.

- **긴급 점검 중 admin:** 요금제 한도와 관계없이 허용하며 `audit_required`는 `True`다.
- **긴급 점검 중 그 외 역할:** 요금제와 관계없이 `503`으로 차단한다.
- **정상 모드:** 한도를 초과하면 `429`로 차단하며, `admin`에게도 일반 요금제 한도를 동일하게 적용한다.

근거 · [2026-12-19_rate-limit.md](../canvases/2026-12-19_rate-limit.md) (REASONS 2·긴급 점검과 관리자 접근)

## 응답과 재시도 기준

요청 판단 결과에 따른 상태 코드, 재시도 대기 시간, 감사 플래그 규칙은 다음과 같다.

- **허용 시:** `status_code`는 `200`, `retry_after_seconds`는 `0`을 반환한다.
- **차단 시:** `retry_after_seconds`는 `window_remaining_seconds`를 초 단위로 올림하되 최소 `1`초로 반환한다.
- **감사 플래그:** 긴급 점검 중 `admin` 응답에서만 `audit_required`를 `True`로 반환하고, 나머지 모든 응답에서는 `False`를 반환한다.

근거 · [2026-12-19_rate-limit.md](../canvases/2026-12-19_rate-limit.md) (REASONS 3·응답과 재시도 기준)

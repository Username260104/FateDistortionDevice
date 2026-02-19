# 📜 프로젝트 변경 이력 (Story)

## 2026-02-04
- **[문서화] 프로젝트 상태 현행화 및 문서 최신화 (GAP Analysis)**
  - `SPEC.md`와 실제 코드 간의 불일치 수정 완료.
  - **[삭제]** `HorizontalPrinter.py` 및 `DirectTextPrinter.py`: 현재 디렉토리 내 파일 부재로 기능 명세에서 제외. (단순 텍스트 출력 모드로 통합)
  - `FateDistortionDevice.py` v0.9.0 기준 명세 업데이트 (단순 텍스트 출력, 로그 저장, 오프라인 모드).
- **[기능추가] 수동 텍스트 출력 도구 개발 (v1.1)**
  - 파일: `TextPrinter.py`
  - 기능: CLI 인자 실행 지원(`python TextPrinter.py "메시지"`) 및 대화형 모드 겸용.
  - 개선: `PermissionError` 발생 시 `chmod` 안내 메시지 추가, 소스 코드 모듈화(`get_printer`, `print_text`).
  - 특징: 출력 전후 5줄 공백 확보, 실행 시 불필요한 자동 출력 제거(Silent Start), EUC-KR 인코딩 지원.
- **[기능개선] 출력 후 자동 급지(Feed) 추가**
  - `DirectTextPrinter.py` 관련 기록은 유지하되, 현재 해당 파일이 `admin@...` 형태로 변형되었거나 유실되었음을 확인함. (정리 대상)

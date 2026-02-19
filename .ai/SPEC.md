# 📄 기능 명세서 (Specification)

## 1. 프로젝트 개요
- **프로젝트명**: 운명왜곡장치 (Fate Distortion Device)
- **버전**: v0.9.1
- **최종 업데이트**: 2026-02-04
- **설명**: 사용자에게 엉뚱하고 창의적인 '운명(행동 지령)'을 인쇄하여 제공하는 인터랙티브 하드웨어 장치입니다. Gemini AI를 활용하여 무한한 운명을 생성하거나, 오프라인 시 미리 준비된 데이터를 사용합니다.

## 2. 시스템 아키텍처
본 프로젝트는 라즈베리파이(Raspberry Pi) 기반의 Python 애플리케이션으로 동작하며, 다음과 같은 하드웨어 구성요소와 상호작용합니다.

- **Main Controller**: Raspberry Pi (Python Script)
- **Input**: Push Button (GPIO), Keyboard (Dev Mode)
- **Output**: Thermal Printer (Serial, ESC/POS), Console Log
- **AI Engine**: Google Gemini API (Generative AI)

## 3. 핵심 기능

### 3.1. 운명 생성 (Fate Generation)
- **Online Mode**: Google Gemini API를 호출하여 "엉뚱하고 창의적인 행동 지령"을 1문장으로 생성합니다.
  - *Prompt*: "사용자에게 시키고 싶은 아주 엉뚱하고 창의적인 행동 하나만 딱 한 문장으로 지시해줘."
  - *Personality*: 창의적, 명령조, 유머러스함.
- **Offline Mode**: 네트워크 연결 실패 시, 내장된 100개 이상의 `OFFLINE_ACTIONS` 중 하나를 무작위로 선택합니다.
- **Secret Mode**: 10%의 확률로 '철학적인 메시지'를 출력할 수 있습니다.

### 3.2. 인쇄 시스템 (Printing System)
- **텍스트 출력**: `FateDistortionDevice.py`는 `python-escpos` 라이브러리를 사용하여 텍스트를 직접 출력합니다.
- **자동 급지**: 출력 완료 후 용지를 자동으로 밀어올려(Feed) 뜯기 편하게 합니다.
- **인코딩**: 한글 출력을 위해 `EUC-KR` 인코딩을 사용합니다.

### 3.3. 수동 인쇄 (Manual Printing)
- **TextPrinter (v1.1)**:
  - `TextPrinter.py`는 사용자가 입력한 텍스트를 즉시 출력하는 보조 도구입니다.
  - **CLI 모드**: `python TextPrinter.py "출력할 내용"` 명령으로 실행 시, 즉시 인쇄하고 종료하는 기능을 지원합니다.
  - **대화형 모드**: 인자 없이 실행 시, 지속적으로 입력을 받아 출력하는 쉘 환경을 제공합니다.
  - 줄바꿈(`\n`) 지원 및 출력 전후 공백 자동 삽입.

### 3.4. 하드웨어 인터페이스
- **트리거 감지**: 
  - GPIO 18번 핀에 연결된 버튼 입력을 감지합니다.
  - 디바운싱(Debounce) 처리가 적용되어 있습니다.
  - 개발 환경(Windows)에서는 키보드 입력을 대체 트리거로 지원합니다.
- **상태 표시**: 콘솔 로그를 통해 현재 상태(대기 중, 생성 중, 출력 중, 쿨타임 등)를 표시합니다.

## 4. 기술 스택 (Tech Stack)
- **Language**: Python 3.x
- **Libraries**:
  - `RPi.GPIO`: 하드웨어 GPIO 제어
  - `python-escpos`: 시리얼 열전사 프린터 제어
  - `requests`: REST API 통신
- **External API**: Google Gemini API (gemini-1.5-flash)

## 5. 데이터 관리
- **로그 저장**: 모든 운명 생성 기록은 `fate_history.csv` 파일에 Timestamp, Mode(Online/Offline), Content로 저장됩니다.

## 6. 파일 구조
- `FateDistortionDevice.py`: 메인 애플리케이션 (운명 생성 및 제어)
- `TextPrinter.py`: 사용자 입력 기반 단순 텍스트 출력 유틸리티
- `.ai/`: 프로젝트 문서 관리 (SPEC, STORY, GEMINI)
- `fate_history.csv`: 운명 생성 로그 (자동 생성)
- `assets/`: 리소스 폴더


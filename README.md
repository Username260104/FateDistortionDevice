# Fate Distortion Device (운명 왜곡 장치)

**Fate Distortion Device**는 사용자에게 엉뚱하고 재미있는 행동 지령(운명)을 내려주는 인터랙티브 파이썬 프로그램입니다.  
Google Gemini API를 활용하여 창의적인 미션을 생성하거나, 오프라인 데이터베이스에 저장된 수백 가지의 기발한 행동을 제안합니다.

## ✨ 주요 기능

*   **운명 생성 (Fate Generation)**: 
    *   **Online Mode**: Google Gemini API를 통해 매번 새롭고 창의적인 미션을 생성합니다.
    *   **Offline Mode**: 네트워크 연결이 없거나 API 키가 없는 경우, 내장된 300여 개의 엉뚱한 행동 데이터베이스를 사용합니다.
*   **하드웨어 연동 (Hardware Integration)**:
    *   **Raspberry Pi GPIO**: 물리 버튼을 연결하여 운명 자판기처럼 사용할 수 있습니다.
    *   **Thermal Printer (ESC/POS)**: 영수증 프린터와 연결하여 미션을 종이로 출력해 줍니다.
*   **로그 기록 (Logging)**: 수행된 모든 미션은 `fate_history.csv` 파일에 타임스탬프와 함께 기록됩니다.

## 🛠️ 설치 및 실행 방법

### 1. 필수 요구 사항 (Prerequisites)
*   Python 3.x
*   (선택 사항) Google Gemini API Key
*   (선택 사항) Raspberry Pi, Thermal Printer, Button

### 2. 라이브러리 설치
필요한 파이썬 라이브러리를 설치합니다.
```bash
pip install requests
```
하드웨어(라즈베리파이, 프린터) 기능을 사용하려면 추가 라이브러리가 필요합니다.
```bash
pip install RPi.GPIO python-escpos
```

### 3. 환경 변수 설정 (선택 사항)
Gemini API를 사용하려면 환경 변수에 API 키를 등록하거나 코드 내 `API_KEY` 변수를 직접 수정하세요.
*   환경 변수명: `GEMINI_API_KEY`

### 4. 실행
터미널에서 다음 명령어를 입력하여 프로그램을 시작합니다.
```bash
python FateDistortionDevice.py
```

## 🎮 사용 방법
1.  프로그램이 실행되면 "운명을 기다리는 중..." 메시지가 표시됩니다.
2.  연결된 버튼을 누르거나(하드웨어 모드), 키보드 엔터 키를 누르면(PC 모드) 운명 생성이 시작됩니다.
3.  잠시 후 화면이나 프린터를 통해 당신의 운명이 출력됩니다.
4.  주어진 지령을 수행하며 즐거운 시간을 보내세요!

## ⚠️ 주의 사항
*   이 프로그램은 윈도우와 리눅스(라즈베리파이) 환경 모두에서 동작하도록 설계되었습니다.
*   프린터가 연결되지 않은 경우 화면에 시뮬레이션 된 텍스트가 출력됩니다.

## 📝 라이선스
이 프로젝트는 MIT 라이선스를 따릅니다.

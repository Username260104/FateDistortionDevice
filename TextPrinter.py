import os
import sys

# ==========================================
# [설정 영역]
# ==========================================
SERIAL_PORT = "/dev/serial0"
BAUD_RATE = 9600

# ==========================================
# [라이브러리 로드]
# ==========================================
PRINTER_AVAILABLE = False
try:
    from escpos.printer import Serial
    PRINTER_AVAILABLE = True
except ImportError:
    pass # 여기서 메시지 출력하면 CLI 실행 시 노이즈가 될 수 있음

def get_printer():
    """프린터 객체를 반환하거나 실패 시 None 반환"""
    if not PRINTER_AVAILABLE:
        print("[Warning] python-escpos 모듈 미설치 (시뮬레이션 모드)")
        return None

    if "Win" in os.name or "nt" in os.name:
        print("[System] Windows 환경 감지 (시뮬레이션 모드)")
        return None
    
    if not os.path.exists(SERIAL_PORT):
        print(f"[Error] 시리얼 포트 없음: {SERIAL_PORT} (시뮬레이션 모드)")
        return None

    try:
        return Serial(devfile=SERIAL_PORT, baudrate=BAUD_RATE, timeout=1)
    except PermissionError:
        print(f"[Error] 권한 부족: {SERIAL_PORT} 접근 불가")
        print(">>> 'sudo chmod 666 {SERIAL_PORT}' 또는 root 권한으로 실행해주세요.")
        return None
    except Exception as e:
        print(f"[Error] 프린터 연결 실패: {e} (시뮬레이션 모드)")
        return None

def print_text(printer, text):
    """주어진 텍스트를 프린터(혹은 화면)에 출력"""
    # 이스케이프 문자 처리 (\\n -> \n)
    content = text.replace(r"\n", "\n")
    
    if printer:
        try:
            # Header
            printer._raw(b"\n" * 3)
            
            # Body (EUC-KR)
            encoded_content = content.encode("euc-kr", errors="replace")
            printer._raw(encoded_content)

            # Footer
            printer._raw(b"\n" * 5)
            
            print(f"[System] 출력 완료 ({len(content)}자)")
        except Exception as e:
            print(f"[Error] 인쇄 실패: {e}")
    else:
        # 시뮬레이션 출력
        print("\n[Virtual Print] " + "="*20)
        print("(Blank 3 Lines)")
        print(content)
        print("(Blank 5 Lines)")
        print("="*36)

def main():
    # 1. 프린터 연결
    printer = get_printer()

    # 2. CLI 인자 처리 (한 줄 실행 모드)
    # 예: python TextPrinter.py "안녕하세요"
    if len(sys.argv) > 1:
        # 인자들을 공백으로 연결하여 하나의 메시지로 취급
        message = " ".join(sys.argv[1:])
        print(f">>> CLI 모드 실행: '{message}'")
        print_text(printer, message)
        
        # 프린터 정리 후 종료
        if printer:
            try: printer.close()
            except: pass
        return

    # 3. 대화형 모드
    print(">>> TextPrinter Tool (Ver.1.1) <<<")
    print(">>> 텍스트를 입력하면 영수증 프린터로 즉시 출력합니다.")
    print(">>> 종료: 'exit', 'quit' / 강제종료: Ctrl+C")
    print(">>> TIP: 실행 시 인자로 텍스트를 넘기면 즉시 출력됩니다.")
    print("-" * 50)

    try:
        while True:
            try:
                raw_input = input("\n[입력]: ")
            except EOFError:
                break

            trimmed_input = raw_input.strip()
            if trimmed_input.lower() in ["exit", "quit"]:
                print(">>> 종료합니다.")
                break
            
            if not trimmed_input:
                continue

            print_text(printer, raw_input)

    except KeyboardInterrupt:
        print("\n>>> 사용자 중단")
    finally:
        if printer:
            try: printer.close()
            except: pass

if __name__ == "__main__":
    main()

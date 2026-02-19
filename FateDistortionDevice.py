import time
import random
import requests
import os
import sys
import datetime
import csv
import select

# ==========================================
# [버전 및 메타데이터]
# ==========================================
__version__ = "0.9.0"
__last_updated__ = "2026-01-04"
__author__ = "Antigravity & User"

# RPi.GPIO와 escpos 라이브러리는 라즈베리파이가 아닌 환경(예: 윈도우 개발)에서도
# 코드 흐름을 테스트할 수 있도록 안전하게 import 합니다.
try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False
    print("[Warning] RPi.GPIO 모듈을 찾을 수 없습니다. (테스트 모드로 동작)")

try:
    from escpos.printer import Serial
    PRINTER_AVAILABLE = True
except ImportError:
    PRINTER_AVAILABLE = False
    print("[Warning] python-escpos 모듈을 찾을 수 없습니다. (프린터 기능 불가)")

# ==========================================
# [설정 영역]
# ==========================================

# 1. API 키
DEFAULT_API_KEY_MSG = "YOUR_GOOGLE_GEMINI_API_KEY_HERE"
API_KEY = os.getenv("GEMINI_API_KEY", DEFAULT_API_KEY_MSG)

# 2. 하드웨어 설정
BUTTON_PIN = 18
SERIAL_PORT = "/dev/serial0"
BAUD_RATE = 9600 

# 3. 파일 경로 설정 (스크립트 위치 기준 절대 경로)
BASE_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIRECTORY, "fate_history.csv")

SYSTEM_PROMPT = "당신은 사용자에게 엉뚱하고 재미있는 행동 지령을 내리는 '운명 자판기'입니다. 답변은 반드시 1문장으로 짧게, 명령조로 끝내세요. 예: '지금 당장 춤을 추시오.'"

# ==========================================
# [데이터 자료]
# ==========================================

OFFLINE_ACTIONS = [
    "오른쪽 양말을 벗어 왼쪽 귀에 대고 우주의 소리를 경청하십시오.",
    "지금 즉시 가장 가까운 벽에게 당신의 비밀을 정중히 속삭이십시오.",
    "냉장고를 열고 안에 있는 가장 차가운 물건에게 인사를 건네십시오.",
    "신발을 반대로 신고 거실을 가로지르며 자신이 게라고 상상하십시오.",
    "허공에 숟가락으로 문을 그리고 그 안으로 들어가는 시늉을 하십시오.",
    "갑자기 멈춰 서서 바닥의 무늬가 움직이는지 1분간 관찰하십시오.",
    "리모컨을 전화기처럼 들고 미래의 자신에게 안부 전화를 거십시오.",
    "책 한 권을 머리에 얹고 활자의 존재를 의심하며 제자리를 도십시오.",
    "창문을 향해 손을 흔들며 보이지 않는 관객들에게 감사를 표하십시오.",
    "물 한 잔을 떠서 그 물에게 오늘 하루가 어땠는지 물어보십시오.",
    "지금 당장 책상 아래로 들어가 지구의 핵을 느끼려고 노력하십시오.",
    "거울을 보고 자신의 눈동자 속에 있는 다른 차원의 입구를 찾으십시오.",
    "양손을 날개처럼 펼치고 펭귄의 걸음걸이로 부엌까지 행진하십시오.",
    "가장 아끼는 물건에게 사과하고 그 이유를 마음속으로만 생각하십시오.",
    "눈을 감고 보라색 코끼리가 춤추는 장면을 10초간 상상하십시오.",
    "지금 신고 있는 신발에게 오늘 수고했다며 쓰다듬어 주십시오.",
    "갑자기 박수를 세 번 치고 아무 일도 없었던 것처럼 행동하십시오.",
    "베개를 안고 식물과 텔레파시를 시도하십시오.",
    "장을 향해 손가락질하며 '그곳에 있었군요!'라고 외치십시오.",
    "모든 전자 기기의 전원을 끄고 전기 흐름 소리에 귀를 기울이십시오.",
    "바지 주머니에 손을 넣고 없는 동전을 찾는 척 연기하십시오.",
    "지금 당장 노래를 부르지 말고 가사만 낭송하십시오.",
    "자신의 그림자에게 먼저 악수를 청하십시오.",
    "투명한 컵을 들고 마치 뜨거운 차가 들어있는 것처럼 호호 불어 마시십시오.",
    "방의 모서리로 가서 그곳이 세상의 중심이라고 선포하십시오.",
    "지금부터 5분 동안 '네'라는 대답 대신 고개만 끄덕이십시오.",
    "가상의 껌을 씹으며 풍선을 크게 부는 시늉을 하십시오.",
    "탁자 밑에 숨어 지나가는 바람을 피하십시오.",
    "자신의 무릎에게 농담을 건네고 스스로 웃으십시오.",
    "지금 당장 혀를 내밀고 공기의 맛을 감별해 보십시오.",
    "지금 당장 입고 있는 상의의 냄새를 맡고 어제 먹은 점심 메뉴를 유추하십시오.",
    "오른쪽 눈만 윙크하며 왼쪽 눈으로는 세상의 진실을 응시하십시오.",
    "책상 위 아무 물건이나 집어 들고 그것을 성물처럼 두 손으로 받드십시오.",
    "지금부터 10초 동안 숨을 멈추고 시간이 정지했다고 믿으십시오.",
    "자신의 정수리를 손바닥으로 누르며 외계신호를 차단하십시오.",
    "바닥에 떨어진 머리카락을 찾아 그것이 당신의 분신이라고 선포하십시오.",
    "갑자기 박수를 한 번 치고 허공에 떠다니는 먼지를 잡는 시늉을 하십시오.",
    "양쪽 귀를 막고 내면의 소리에 집중하며 고개를 끄덕이십시오.",
    "지금 당장 의자에서 일어나 투명한 훌라후프를 돌리십시오.",
    "스마트폰 화면을 끄고 검은 화면에 비친 자신에게 경례하십시오.",
    "입안에 공기를 가득 넣고 복어처럼 부풀려 위협적인 표정을 지으십시오.",
    "다리를 꼬고 앉아 발끝으로 허공에 자신의 이름을 쓰십시오.",
    "지금 당장 가장 가까운 벽을 손바닥으로 밀어내며 결계를 치십시오.",
    "천장의 전등을 노려보며 그것이 인공 태양이라고 상상하십시오.",
    "주머니에 손을 넣고 보이지 않는 열쇠를 돌려 차원을 여십시오.",
    "혀를 내밀어 공기 중의 습도를 측정하는 기계가 되십시오.",
    "지금 당장 양손을 깍지 끼고 기지개를 켜며 몸의 길이를 1cm 늘리십시오.",
    "발바닥으로 바닥을 긁으며 지하 세계에 신호를 보내십시오.",
    "아무 책이나 펼쳐서 7번째 줄의 3번째 글자를 큰 소리로 읽으십시오.",
    "자신의 그림자를 밟고 서서 그림자가 도망가지 못하게 제압하십시오.",
    "지금 당장 고개를 왼쪽으로 90도 꺾고 세상의 기울기를 확인하십시오.",
    "손가락으로 안경을 추어올리는 척하며(안경이 없어도) 지적인 척하십시오.",
    "컵에 담긴 물을 시계 반대 방향으로 흔들며 시간을 되돌리십시오.",
    "책상 밑을 내려다보며 숨어있는 가상의 친구에게 손을 흔드십시오.",
    "지금 당장 어깨를 으쓱하며 세상 모든 짐을 털어버리는 연기를 하십시오.",
    "검지 손가락 두 개를 맞대고 E.T.와 교신을 시도하십시오.",
    "눈을 가늘게 뜨고 앞에 있는 사물의 오라(Aura)를 관찰하십시오.",
    "자신의 무릎을 탁 치며 깨달음을 얻은 도인처럼 웃으십시오.",
    "지금 당장 엉덩이를 의자 깊숙이 넣고 중력과의 일체감을 느끼십시오.",
    "손목시계(혹은 손목)를 보고 약속 시간에 늦은 토끼처럼 서두르는 척하십시오.",
    "허공에 주먹질을 하며 보이지 않는 악당을 물리치십시오.",
    "머리카락을 한 줌 쥐고 뇌세포를 자극하여 천재성을 깨우십시오.",
    "지금 당장 입술을 내밀고 투명한 빨대로 공기를 마시십시오.",
    "책상 모서리를 손가락으로 따라 그리며 결계를 강화하십시오.",
    "발가락을 꼼지락거려 신발 속의 공기 순환을 도우십시오.",
    "자신의 귓불을 잡아당기며 늘어나는 피부의 탄력을 확인하십시오.",
    "지금 당장 눈알을 굴려 안구 운동을 하고 시야를 새로고침하십시오.",
    "양손을 허리에 얹고 슈퍼히어로 자세로 10초간 당당하게 서 있으십시오.",
    "코를 찡그리며 냄새를 맡고 이 공간의 향기를 분석하십시오.",
    "손바닥에 입김을 불고 냄새를 맡아 자신의 건강 상태를 체크하십시오.",
    "지금 당장 책상을 두드려 모스 부호로 구조 요청을 보내십시오.",
    "의자를 살짝 돌려 앉아 시각의 변화를 통해 창의력을 얻으십시오.",
    "자신의 배를 쓰다듬으며 소화기관에게 격려의 말을 건네십시오.",
    "허공을 향해 손가락 총을 쏘고 후 불어 연기를 끄십시오.",
    "지금 당장 고개를 숙여 자신의 발목을 잡고 유연성을 테스트하십시오.",
    "눈을 감고 제3의 눈을 뜨려고 미간에 힘을 주십시오.",
    "손톱을 서로 부딪쳐 딱딱 소리를 내며 리듬을 만드십시오.",
    "입을 크게 벌려 하품을 하고 영혼을 잠시 내보냈다가 들이마시십시오.",
    "지금 당장 턱을 괴고 로댕의 '생각하는 사람' 포즈를 취하십시오.",
    "양팔을 벌려 비행기 흉내를 내며 방을 한 바퀴 도십시오.",
    "왼손으로 오른손을 잡고 처음 만난 사람처럼 어색하게 악수하십시오.",
    "지금 당장 눈을 크게 뜨고 공기 중의 먼지 입자 하나에게 이름을 지어주십시오.",
    "의자에서 일어나 자신의 그림자를 밟지 않으려고 깡충깡충 뛰며 이동하십시오.",
    "가장 가까운 책을 펼쳐 42페이지의 첫 번째 단어를 낭독하십시오.",
    "바닥에 엎드려 개미의 시선으로 방 안의 지형을 1분간 정찰하십시오.",
    "옷장을 열고 입지 않는 옷에게 최신 패션 트렌드에 대해 조언을 구하십시오.",
    "지금부터 30초 동안 숨을 내쉴 때마다 '시스템 오류'라고 작게 속삭이십시오.",
    "방금 마신 물이 1억 년 전 공룡의 눈물이었다고 믿고 경건해지십시오.",
    "엄지발가락에 온 신경을 집중하고 지구 반대편으로 텔레파시를 보내십시오.",
    "벽에 귀를 대고 건물의 심장 박동 소리를 들으려 노력하십시오.",
    "주먹을 쥐고 망원경처럼 눈에 댄 뒤 창밖을 외계 행성 보듯 관찰하십시오.",
    "주머니 속에 보이지 않는 요정이 있다고 가정하고 정중히 안부를 물으십시오.",
    "지금 당장 뒤로 돌아서서 1초 전의 과거에게 작별의 손 키스를 날리십시오.",
    "휴대폰을 거꾸로 들고 화면 속의 데이터가 쏟아지지 않도록 조심하십시오.",
    "양말을 손에 끼고 인형극을 하듯 진지하게 독백을 하십시오.",
    "지금 있는 공간의 냄새를 맡고 그것을 색깔로 정의해 보십시오.",
    "가상의 계단을 오르는 마임을 하며 천장을 향해 한 걸음씩 올라가십시오.",
    "자신의 이름을 20번 빠르게 반복하여 그 단어의 의미를 완전히 잊어버리십시오.",
    "손바닥에 검지로 '운명'이라고 쓰고 주먹을 꽉 쥐어 단어를 으스러뜨리십시오.",
    "갑자기 큰 소리로 '하하하!' 웃고 왜 웃었는지 스스로에게 비밀로 하십시오.",
    "책상 모서리를 쓰다듬으며 '괜찮아, 다 잘 될 거야'라고 사물에게 위로를 건네십시오.",
    "지금 당장 눈을 감고 자신이 3미터 거인으로 변했다고 최면을 거십시오.",
    "방 한가운데 서서 자신이 시계바늘인 것처럼 아주 천천히 회전하십시오.",
    "허공에 매달린 보이지 않는 끈을 잡고 필사적으로 줄다리기를 하십시오.",
    "입안에 뜨거운 감자가 있는 것처럼 행동하며 '호호' 소리를 내십시오.",
    "지금 입고 있는 옷의 단추나 지퍼에게 당신을 지켜줘서 고맙다고 묵념하십시오.",
    "가장 싫어하는 음식의 맛을 생생하게 떠올리며 황홀한 표정을 지으십시오.",
    "검지 손가락으로 공중에 네모난 문을 그리고 그곳을 통해 다른 차원으로 탈출하십시오.",
    "지금 당장 신발 끈을 다시 묶으며(혹은 묶는 시늉을 하며) 지구를 단단히 고정한다고 상상하십시오.",
    "거울 속의 자신과 가위바위보를 하여 이길 때까지 멈추지 마십시오.",
    "빗이나 펜을 마이크처럼 잡고 음소거 상태로 록스타처럼 절규하십시오.",
    "침대 밑이나 소파 아래를 확인하고 몬스터가 없음에 진심으로 실망하십시오.",
    "천장에 붙어 있는 가상의 파리를 눈동자로만 집요하게 추적하십시오.",
    "지금부터 1분 동안 관절이 녹슨 로봇처럼 삐걱대며 걸으십시오.",
    "자신의 귓볼을 만지며 이것이 외계인과 교신하는 안테나라고 의심하십시오.",
    "방의 조명을 끄고 어둠에게 '오랜만이야, 친구'라고 인사하십시오.",
    "물건 하나를 높이 들어 올리고 '심바!'라고 외치며 왕위 계승식을 거행하십시오.",
    "바닥에 떨어진 머리카락 하나를 주워 고대 유물처럼 소중히 관찰하십시오.",
    "지금 당장 혀로 윗니의 개수를 세어보고 그 숫자를 국가 기밀로 분류하십시오.",
    "창문에 입김을 불고 그 흐릿함 속에서 미래의 로또 번호를 찾으십시오.",
    "양손으로 머리를 감싸 쥐고 지구가 회전하는 속도를 느끼려 애쓰십시오.",
    "지금 당장 방문을 열고 아무도 없는 거실을 향해 '다녀왔습니다'라고 인사하십시오.",
    "컵을 들고 건배를 제의하듯 허공에 부딪히며 '우리의 오류를 위하여'라고 외치십시오.",
    "눈을 감고 자신이 물속에 잠겨 있다고 상상하며 숨을 참으십시오.",
    "오른손으로 왼쪽 어깨를, 왼손으로 오른쪽 어깨를 감싸고 스스로를 안아주십시오.",
    "지금 당장 발가락으로 가위바위보를 연습하십시오.",
    "책상 위나 바닥에 있는 먼지를 손가락으로 찍어 분석하십시오.",
    "갑자기 멈춰 서서 자신의 몸이 물로 이루어져 있는지 확인하듯 팔을 찔러보십시오.",
    "식물이나 꽃에게 다가가 오늘 날씨에 대한 그들의 의견을 경청하십시오.",
    "지금 당장 바닥에 누워 천장이 바닥이라고 상상하십시오."
]

PHILOSOPHY_TEXT = (
    "거칠게 말하면 인간이란 찰나 있는 유기물 덩어리이며, "
    "우주의 관점에서 보면 먼지보다 작은 존재입니다. "
    "하지만 그렇기에 우리의 모든 순간은 역설적으로 위대합니다."
)

# ==========================================
# 1) 유틸리티 함수 (랜덤 날짜, 로그 저장)
# ==========================================

def get_random_date():
    """1980년 ~ 2080년 사이의 랜덤한 날짜 문자열 생성 (MM-DD-YYYY)"""
    start_date = datetime.date(1980, 1, 1)
    end_date = datetime.date(2080, 12, 31)
    
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    
    random_number_of_days = random.randrange(days_between_dates)
    random_date = start_date + datetime.timedelta(days=random_number_of_days)
    
    return random_date.strftime("%m-%d-%Y")

def save_log(mode, content):
    """실행 기록을 CSV 파일에 저장"""
    try:
        # 파일이 없으면 헤더 작성
        file_exists = os.path.isfile(LOG_FILE)
        
        with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['Timestamp', 'Mode', 'Content'])
            
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([timestamp, mode, content])
            print(f"[Log] 기록 저장 완료: {timestamp}")
            
    except Exception as e:
        print(f"[Log Error] 로그 저장 실패 (경로: {LOG_FILE}): {e}")

# ==========================================
# 2) FateDevice 클래스 (하드웨어 관리 및 로직)
# ==========================================

class FateDevice:
    def __init__(self):
        self.printer = None
        self.setup_gpio()
        self.connect_printer()

    def setup_gpio(self):
        if GPIO_AVAILABLE:
            GPIO.setwarnings(False)
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            print("[System] GPIO 초기화 완료")
        else:
            print("[System] GPIO 모킹 모드 활성화 (키보드 입력만 가능)")

    def connect_printer(self):
        """프린터 연결 시도 (재연결 시에도 사용)"""
        if not PRINTER_AVAILABLE:
            return

        # 기존 연결이 있다면 닫기
        if self.printer:
            try:
                self.printer.close()
            except:
                pass
            self.printer = None

        if not os.path.exists(SERIAL_PORT):
            # 개발 환경인 경우 조용히 넘어감
            if "Win" in os.name or "nt" in os.name: 
                return
            print(f"[Error] 시리얼 포트가 존재하지 않습니다: {SERIAL_PORT}")
            return

        try:
            self.printer = Serial(devfile=SERIAL_PORT, baudrate=BAUD_RATE, timeout=1)
            print(f"[System] 텍스트 프린터 연결 성공 ({SERIAL_PORT})")
        except Exception as e:
            print(f"[Error] 프린터 연결 실패: {e}")
            self.printer = None

    def get_gemini_fate(self):
        """Gemini API 호출"""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={API_KEY}"
        headers = {'Content-Type': 'application/json'}
        data = {
            "contents": [{"parts": [{"text": "사용자에게 시키고 싶은 아주 엉뚱하고 창의적인 행동 하나만 딱 한 문장으로 지시해줘."}]}],
            "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "generationConfig": {
                "temperature": 1.2,  # 창의성 증가
                "maxOutputTokens": 100
            }
        }

        try:
            response = requests.post(url, headers=headers, json=data, timeout=5)
            if response.status_code == 200:
                return response.json()['candidates'][0]['content']['parts'][0]['text'].strip()
            else:
                print(f"[Network] API Error: {response.status_code}")
                return None
        except Exception as e:
            print(f"[Network] 연결 실패: {e}")
            return None

    def print_mission(self, text):
        """미션 내용을 출력 (실패 시 재연결 시도)"""
        fake_date = get_random_date()
        full_text = f"\n{fake_date}\n{text}\n"

        if self.printer is None:
            # 1차 시도: 연결이 없다면 연결 시도
            print("[System] 프린터 연결 시도 중...")
            self.connect_printer()

        if self.printer:
            try:
                print("[System] 텍스트 출력 전송 중...")
                encoded_content = full_text.encode('euc-kr', errors='replace')
                
                # 전송 및 하단 여백
                self.printer._raw(encoded_content)
                self.printer._raw(b"\n\n\n") 
                return True
                
            except Exception as e:
                print(f"[Error] 인쇄 중 오류 발생: {e}")
                print("[System] 프린터 연결 재설정 중...")
                # 연결이 끊어졌을 수 있으므로 재접속 시도
                self.connect_printer()
                # (옵션) 재시도는 하지 않고 다음 턴을 기약함 (무한 루프 방지)
        else:
            # 프린터가 없으면 화면에만 출력
            print(f"\n[Simulation Print]\n{full_text}\n")
            return False

    def check_trigger(self):
        """버튼 또는 키보드 입력을 확인"""
        # 1. GPIO 버튼 확인
        if GPIO_AVAILABLE:
            if GPIO.input(BUTTON_PIN) == False:
                time.sleep(0.05) # Debounce
                if GPIO.input(BUTTON_PIN) == False:
                    return "BUTTON"

        # 2. 키보드(stdin) 확인 - 윈도우 호환성 문제 해결
        # Windows에서는 select.select가 파일에 대해 작동하지 않으므로 msvcrt 사용 필요하지만
        # 여기서는 간단히 로직 분기 처리
        if sys.platform != 'win32':
            if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                sys.stdin.readline()
                return "KEYBOARD"
        else:
            # Windows 개발 환경용 (Enter 키를 누르면 동작하도록 msvcrt 사용 예시)
            import msvcrt
            if msvcrt.kbhit():
                # 버퍼 비우기
                while msvcrt.kbhit():
                    msvcrt.getch()
                return "KEYBOARD_WIN"
            
        return None

    def flush_input(self):
        """입력 대기열 비우기 (버튼 떼기 대기 포함)"""
        # 스탠다드 입력 비우기
        if sys.platform != 'win32':
             while sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                sys.stdin.readline()
        
        # 버튼이 눌려있다면 뗄 때까지 대기
        if GPIO_AVAILABLE:
            while GPIO.input(BUTTON_PIN) == False:
                time.sleep(0.1)

    def cleanup(self):
        print("\n>>> 시스템 종료 절차 시작...")
        if self.printer:
            try:
                self.printer.close()
            except:
                pass
        
        if GPIO_AVAILABLE:
            GPIO.cleanup()
        print("[System] 리소스 정리 완료")

# ==========================================
# 3) 메인 루프
# ==========================================

def main():
    print(f">>> Fate Distortion Device (Ver.{__version__}) <<<")
    print(f">>> 로그 저장 경로: {LOG_FILE}")
    print(">>> 시스템 초기화 중...")

    if API_KEY == DEFAULT_API_KEY_MSG:
        print("[Warning] API 키가 설정되지 않았습니다. (오프라인 모드로만 작동)")

    device = FateDevice()
    session_count = 0
    ready_msg_shown = False 
    
    try:
        while True:
            if not ready_msg_shown:
                print(f"\r>>> [대기 중] 운명을 기다리는 중...", end="", flush=True)
                ready_msg_shown = True

            trigger_source = device.check_trigger()
            
            if trigger_source:
                print(f"\n\n[Input] 운명 왜곡 요청 #{session_count + 1} (Source: {trigger_source})")
                
                # 3초 서스펜스
                print(">>> 운명 왜곡 지점 생성중...")
                time.sleep(3)

                session_count += 1
                
                # 내용 생성
                mission = device.get_gemini_fate()
                mode = "ONLINE"
                
                if mission is None:
                    mission = random.choice(OFFLINE_ACTIONS)
                    mode = "OFFLINE"
                    if random.random() < 0.1:
                        mission = PHILOSOPHY_TEXT
                        mode = "SECRET"

                print(f"[Action] 결과: {mission}")
                
                # 출력 (Device 클래스 내부에서 재연결 처리)
                device.print_mission(mission)

                # 로그 저장
                save_log(mode, mission)
                
                # 5초 쿨타임
                print(">>> 운명 정렬 중...")
                time.sleep(5)
                
                # 대기열 삭제 (버튼 떼기 대기)
                device.flush_input()
                
                print(">>> 정렬 완료.")
                ready_msg_shown = False

            time.sleep(0.05)

    except KeyboardInterrupt:
        device.cleanup()
        print(">>> 장치가 정상적으로 종료되었습니다.")
    except Exception as e:
        print(f"\n[Critical Error] 예기치 못한 오류: {e}")
        device.cleanup()

if __name__ == "__main__":
    main()

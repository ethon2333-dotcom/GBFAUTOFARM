import pyautogui
import time
import os

# ================= 配置区域 =================
# 自动获取当前脚本所在的文件夹，确保能找到图片
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 图片文件名（请确保文件夹里文件名大小写一致）
OK_IMG = os.path.join(BASE_DIR, 'OK.png')
ATTACK_IMG = os.path.join(BASE_DIR, 'attack.png')
BACK_IMG = os.path.join(BASE_DIR, 'back.png')

# 识别精度：0.7 比较稳健，如果还是找不到，可以试着改到 0.6
CONFIDENCE = 0.7 
# 战斗预计等待时间（秒）
BATTLE_TIME = 0
# ===========================================

def smart_click(image_path, name="按钮", timeout=30, confidence=CONFIDENCE):
    """
    智能点击：增加异常捕获，防止找不到图片时程序崩溃。
    """
    print(f"正在寻找 [{name}]...", end="", flush=True)
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            # 尝试寻找图片
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            
            if location:
                point = pyautogui.center(location)
                pyautogui.click(point)
                print(f" -> [OK] 已点击坐标: {point}")
                return True
        
        except pyautogui.ImageNotFoundException:
            # 如果报了找不到图片的错误，保持沉默，继续下一次循环寻找
            pass
        
        # 稍微等一下，别把 CPU 跑满
        time.sleep(0.1)
    
    print(f" -> [失败] 等待 {timeout}s 后仍未找到。")
    return False

def start_farm():
    print("--- GBF 脚本启动 (1秒后开始，请切换到游戏窗口) ---")
    time.sleep(0)
    
    loop_count = 0
    try:
        while True:
            loop_count += 1
            print(f"\n===== 正在执行第 {loop_count} 轮循环 =====")

            # 1. 点击 OK (可能已经在那，也可能还没跳出来，给 20s 等待)
            smart_click(OK_IMG, "OK确认", timeout=20)
            time.sleep(2)

            # 2. 识别攻击并点击 (这是核心：识别到了立即按)
            # 增加 timeout 到 60s，因为进副本加载需要时间
            if smart_click(ATTACK_IMG, "攻擊按钮", timeout=60, confidence=0.8):


                time.sleep(0.1)
                # 3. 点击两次 Back
                print("准备返回...")
                if smart_click(BACK_IMG, "第一次 Back", timeout=20):
                    time.sleep(1) # 两次点击之间留点缓冲
                    smart_click(BACK_IMG, "第二次 Back", timeout=10)
            
            print(f"第 {loop_count} 轮结束，进入下一轮...")
            time.sleep(1.1)

    except pyautogui.FailSafeException:
        print("\n[安全退出] 检测到鼠标移动至屏幕左上角，脚本已停止。")
    except KeyboardInterrupt:
        print("\n[手动停止] 脚本已由用户关闭。")

if __name__ == "__main__":
    start_farm()
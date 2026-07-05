import cv2
import numpy as np
import pyautogui
import time
import os
import random  # 引入随机数库

# ================= 配置区域 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGES = {
    "OK": os.path.join(BASE_DIR, 'ok.png'),
    "READY": os.path.join(BASE_DIR, 'ready.png'),
    "ATTACK": os.path.join(BASE_DIR, 'attack.png'),
    "BACK": os.path.join(BASE_DIR, 'back.png')
}

THRESHOLD = 0.7        # 识别阈值
TURNS_PER_BATTLE = 1 # 每场战斗执行多少回合
RANDOM_OFFSET = 20      # <--- 【点击随机范围】单位为像素
                       # 比如设为 8，点击位置会在中心点上下左右 8 像素内随机浮动
# ===========================================

def get_max_val(image_path):
    """获取当前屏幕与目标的最高匹配度"""
    try:
        template = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if template is None: return 0
        screenshot = pyautogui.screenshot()
        screen_gray = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2GRAY)
        res = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, _ = cv2.minMaxLoc(res)
        return max_val
    except:
        return 0

def smart_click(image_path, name="按钮", timeout=30, threshold=THRESHOLD):
    """标准的图像识别并【随机】点击"""
    print(f"正在寻找 [{name}]...", end="", flush=True)
    start_time = time.time()
    template = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if template is None: 
        print(f" -> [错误: 找不到文件 {image_path}]")
        return False
    tw, th = template.shape[::-1]

    while time.time() - start_time < timeout:
        screenshot = pyautogui.screenshot()
        screen_np = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        screen_gray = cv2.cvtColor(screen_np, cv2.COLOR_BGR2GRAY)
        res = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)

        if max_val >= threshold:
            # 计算中心点
            center_x = max_loc[0] + tw // 2
            center_y = max_loc[1] + th // 2
            
            # --- 随机化偏移逻辑 ---
            target_x = center_x + random.randint(-RANDOM_OFFSET, RANDOM_OFFSET)
            target_y = center_y + random.randint(-RANDOM_OFFSET, RANDOM_OFFSET)
            
            # 执行点击
            pyautogui.click(target_x, target_y)
            print(f" -> [OK] (坐标: {target_x},{target_y} 匹配度: {max_val:.2f})")
            return True
        time.sleep(0.2)
    print(f" -> [失败] (最高匹配度: {max_val:.2f})")
    return False

def wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=3):
    """连续检测不到 Attack 确认动作已开始"""
    print("等待动作响应...", end="", flush=True)
    gone_count = 0
    while True:
        current_val = get_max_val(IMAGES["ATTACK"])
        if current_val < threshold:
            gone_count += 1
            if gone_count >= confirm_times:
                print(f" -> [确认开始]")
                break
        else:
            gone_count = 0
        time.sleep(0.1)

def start_farm():
    print(f"--- GBF 多回合随机点击版 (回合: {TURNS_PER_BATTLE}, 随机范围: ±{RANDOM_OFFSET}) ---")
    time.sleep(1)
    
    loop_count = 0
    try:
        while True:
            loop_count += 1
            print(f"\n===== 第 {loop_count} 场战斗 =====")

            # 1. 进本
            smart_click(IMAGES["OK"], "进本OK", timeout=10)

            # 2. 回合循环
            for turn in range(1, TURNS_PER_BATTLE + 1):
                print(f"  [回合 {turn}/{TURNS_PER_BATTLE}]")
                
                if smart_click(IMAGES["READY"], f"Ready-{turn}", timeout=60):
                    # 等待动作开始
                    attack_found = False
                    for _ in range(100):
                        if get_max_val(IMAGES["ATTACK"]) >= THRESHOLD:
                            wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=4)
                            attack_found = True
                            break
                        time.sleep(0.1)
                    
                    if attack_found:
                        if turn == TURNS_PER_BATTLE:
                            print("  末动刷新跳结算...")
                            if smart_click(IMAGES["BACK"], "刷新-1", timeout=10):
                                time.sleep(random.uniform(0.5, 1)) # 随机化刷新间隔
                                smart_click(IMAGES["BACK"], "刷新-2", timeout=10)
                        else:
                            print("  执行中间刷新...")
                            smart_click(IMAGES["BACK"], "单刷", timeout=10)
                else:
                    break # 找不到 Ready 可能已经结束或出故障，跳出回合循环
            
            # 每场战斗结束随机休眠，更像真人
            wait_time = random.uniform(1, 2)
            print(f"等待下一场 (随机休眠 {wait_time:.1f}s)...")
            time.sleep(wait_time)

    except pyautogui.FailSafeException:
        print("\n[退出] 鼠标移至左上角触发安全退出。")

if __name__ == "__main__":
    start_farm()
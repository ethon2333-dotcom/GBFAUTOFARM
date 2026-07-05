import cv2
import numpy as np
import pyautogui
import time
import os
import random

# ================= 配置区域 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 确保你的图片文件名与下面一致，并放在脚本同目录下
IMAGES = {
    "OK": os.path.join(BASE_DIR, 'ok.png'),        # 进本/结算确认按钮
    "READY": os.path.join(BASE_DIR, 'ready.png'),  # 回合开始标志
    "ATTACK": os.path.join(BASE_DIR, 'attack.png'),# 攻击按钮（用于判断动画是否开始）
    "BACK": os.path.join(BASE_DIR, 'back.png')     # 刷新/返回按钮
}

THRESHOLD = 0.7       # 识别阈值
RANDOM_OFFSET = 20    # 点击位置随机浮动范围（像素）
READY_TIMEOUT = 8   # 超过这个时间没看到 Ready，就认为战斗结束了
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

def smart_click(image_path, name="按钮", timeout=10, threshold=THRESHOLD):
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
            # 计算中心点并加上随机偏移
            target_x = max_loc[0] + tw // 2 + random.randint(-RANDOM_OFFSET, RANDOM_OFFSET)
            target_y = max_loc[1] + th // 2 + random.randint(-RANDOM_OFFSET, RANDOM_OFFSET)
            
            pyautogui.click(target_x, target_y)
            print(f" -> [OK] (匹配度: {max_val:.2f})")
            return True
        time.sleep(0.2)
    
    print(f" -> [超时]")
    return False

def wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=3):
    """检测 Attack 按钮消失，确认动作已开始"""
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
    print(f"--- GBF 自动战斗脚本 (动态回合+自动收尾版) ---")
    print("提示：将鼠标移至屏幕左上角可强制停止。")
    time.sleep(2)
    
    battle_count = 0
    try:
        while True:
            battle_count += 1
            print(f"\n===== 第 {battle_count} 场战斗开始 =====")

            # 1. 尝试进入副本
            # 即使没看到 OK 也不要紧，后面会有 BACK 逻辑拉回
            smart_click(IMAGES["OK"], "进本OK", timeout=5)

            # 2. 动态回合逻辑
            turn_count = 0
            while True:
                turn_count += 1
                # 寻找 Ready 按钮
                if smart_click(IMAGES["READY"], f"Ready-{turn_count}", timeout=READY_TIMEOUT):
                    
                    # 找到了 Ready，开始检测 Attack 什么时候被按下/消失
                    attack_found = False
                    for _ in range(40): # 5秒内检测 Attack
                        if get_max_val(IMAGES["ATTACK"]) >= THRESHOLD:
                            wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=4)
                            attack_found = True
                            break
                        time.sleep(0.1)
                    
                    if attack_found:
                        # 攻击动作开始后，执行 Back 刷新
                        print("  执行回合刷新...")
                        smart_click(IMAGES["BACK"], "刷新", timeout=5)
                        time.sleep(random.uniform(0.5, 1.0)) # 刷新后稍微等一下加载
                else:
                    # 如果 READY_TIMEOUT 时间内没看到 Ready，跳出回合循环
                    print(f"  [本场结束] 超过 {READY_TIMEOUT}s 未见 Ready。")
                    break
            
            # 3. 战斗收尾逻辑
            # 这里是处理“识别不到 Ready 需要回退”的关键
            print("  执行收尾 Back 以返回 OK 界面...")
            smart_click(IMAGES["BACK"], "收尾Back", timeout=5)
            
            # 4. 场次间隔随机休眠
            wait_time = random.uniform(2, 3)
            print(f"等待 OK 加载中... (休眠 {wait_time:.1f}s)")
            time.sleep(wait_time)

    except pyautogui.FailSafeException:
        print("\n[退出] 检测到安全操作，脚本已停止。")
    except Exception as e:
        print(f"\n[错误] 发生意外: {e}")

if __name__ == "__main__":
    start_farm()
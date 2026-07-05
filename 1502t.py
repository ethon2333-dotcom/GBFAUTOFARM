import cv2
import numpy as np
import pyautogui
import time
import os

# ================= 配置区域 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGES = {
    "OK": os.path.join(BASE_DIR, 'ok.png'),
    "READY": os.path.join(BASE_DIR, 'ready.png'),
    "ATTACK": os.path.join(BASE_DIR, 'attack.png'),
    "BACK": os.path.join(BASE_DIR, 'back.png')
}

THRESHOLD = 0.7  # 识别阈值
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
    """标准的图像识别并点击"""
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
            pyautogui.click(max_loc[0] + tw // 2, max_loc[1] + th // 2)
            print(f" -> [OK] (匹配度: {max_val:.2f})")
            return True
        time.sleep(0.2)
    print(f" -> [失败] (最高匹配度: {max_val:.2f})")
    return False

def wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=3):
    """
    平滑过滤：连续 confirm_times 次检测不到 Attack，才确认它真的消失了。
    """
    print("监测 Attack 消失状态...", end="", flush=True)
    gone_count = 0
    while True:
        current_val = get_max_val(IMAGES["ATTACK"])
        if current_val < threshold:
            gone_count += 1
            if gone_count >= confirm_times:
                print(f" -> [确认消失] (末次匹配度: {current_val:.2f})")
                break
        else:
            gone_count = 0
        time.sleep(0.1)

def start_farm():
    print("--- GBF 逻辑优化版：双重刷新机制 (Back -> Ready -> Back*2) ---")
    time.sleep(2)
    
    loop_count = 0
    try:
        while True:
            loop_count += 1
            print(f"\n===== 第 {loop_count} 轮大循环 =====")

            # 1. 进本确认
            smart_click(IMAGES["OK"], "OK确认", timeout=15)

            # 2. 第一次寻找 READY
            if smart_click(IMAGES["READY"], "第一次 READY", timeout=60):
                
                # 3. 等待第一次 Attack 出现并消失
                print("等待第一动...", end="", flush=True)
                attack_found = False
                for _ in range(100):
                    if get_max_val(IMAGES["ATTACK"]) >= THRESHOLD:
                        print(" -> [Attack 已就绪]")
                        wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=5)
                        attack_found = True
                        break
                    # time.sleep(0.3)
                
                if attack_found:
                    # 4. 关键改动：第一次识别后单击 Back
                    print("执行第一次单刷 Back...")
                    smart_click(IMAGES["BACK"], "单击 Back", timeout=10)
                    
                    # 5. 再次执行 READY 点击
                    if smart_click(IMAGES["READY"], "第二次 READY", timeout=30):
                        print("等待第二动/确认...", end="", flush=True)
                        
                        # 6. 第二次等待 Attack 出现并消失
                        for _ in range(100):
                            if get_max_val(IMAGES["ATTACK"]) >= THRESHOLD:
                                print(" -> [Attack 再次就绪]")
                                wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=5)
                                
                                # 7. 最终步骤：双击 Back
                                print("检测到动作结束，执行双击 Back 跳过结算...")
                                if smart_click(IMAGES["BACK"], "最终 Back-1", timeout=10):
                                    time.sleep(1.0) # 两次点击之间的间隔
                                    smart_click(IMAGES["BACK"], "最终 Back-2", timeout=5)
                                break
                            time.sleep(0.3)
            
            # 轮次结束，短暂休眠防止过快操作
            time.sleep(2)

    except pyautogui.FailSafeException:
        print("\n[退出] 鼠标移至左上角触发安全退出。")

if __name__ == "__main__":
    start_farm()
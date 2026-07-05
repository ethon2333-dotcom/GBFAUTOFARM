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
    if template is None: return False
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
    这样可以防止因为攻击特效遮挡导致的误判。
    """
    print("监测 Attack 消失状态...", end="", flush=True)
    gone_count = 0
    while True:
        current_val = get_max_val(IMAGES["ATTACK"])
        
        if current_val < threshold:
            gone_count += 1
            # 只有连续多次识别不到，才认为真的进入了结算/回合结束
            if gone_count >= confirm_times:
                print(f" -> [确认消失] (末次匹配度: {current_val:.2f})")
                break
        else:
            # 如果中间又识别到了，计数器重置
            gone_count = 0
        
        time.sleep(0.1) # 高频监测

def start_farm():
    print("--- GBF 逻辑优化版：Attack 消失确认机制 ---")
    time.sleep(2)
    
    loop_count = 0
    try:
        while True:
            loop_count += 1
            print(f"\n===== 第 {loop_count} 轮循环 =====")

            # 1. 进入副本
            smart_click(IMAGES["OK"], "OK确认", timeout=15)

            # 2. 点击 READY
            if smart_click(IMAGES["READY"], "READY", timeout=60):
                
                # 3. 等待 Attack 出现
                print("等待进入战斗界面...", end="", flush=True)
                for _ in range(100):
                    if get_max_val(IMAGES["ATTACK"]) >= THRESHOLD:
                        print(" -> [Attack 已就绪]")
                        
                        # 4. 核心：等待 Attack 消失 (带平滑过滤)
                        wait_for_attack_to_disappear(threshold=THRESHOLD, confirm_times=5)
                        
                        # 5. 执行刷新
                        print("检测到动作结束，执行 Back...")
                        if smart_click(IMAGES["BACK"], "第一次 Back", timeout=10):
                            time.sleep(1.2)
                            smart_click(IMAGES["BACK"], "第二次 Back", timeout=5)
                        break
                    time.sleep(0.3)
            
            time.sleep(2)

    except pyautogui.FailSafeException:
        print("\n[退出] 鼠标移至左上角。")


# def debug_attack_value():
#     """
#     专门用于检测 Attack 按钮在不同状态下的匹配得分
#     请运行此函数，并观察控制台输出的数值
#     """
#     print("\n--- 进入调试模式 ---")
#     print("请切换到游戏窗口，手动执行一次攻击，观察数值变化")
#     print("1. 按钮正常显示时得分是多少？")
#     print("2. 攻击特效出现时得分是多少？")
#     print("3. 按钮彻底消失后得分是多少？\n")
    
#     template = cv2.imread(IMAGES["ATTACK"], cv2.IMREAD_GRAYSCALE)
#     if template is None:
#         print("错误：找不到 attack.png")
#         return

#     try:
#         while True:
#             # 实时获取全屏截图并计算匹配度
#             screenshot = pyautogui.screenshot()
#             screen_gray = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2GRAY)
#             res = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
#             _, max_val, _, _ = cv2.minMaxLoc(res)
            
#             # \r 表示在同一行刷新打印内容
#             print(f"\r当前 Attack 匹配得分: {max_val:.4f} ", end="", flush=True)
#             time.sleep(0.05)
#     except KeyboardInterrupt:
#         print("\n调试结束。")

# 修改这里的入口
if __name__ == "__main__":
    start_farm()  # 先把这一行注释掉
    # debug_attack_value() # 运行这个进行实时监测


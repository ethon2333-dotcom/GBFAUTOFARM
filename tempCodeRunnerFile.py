import cv2
import numpy as np
import pyautogui
import time
import os

# ================= 配置区域 =================
# 自动获取当前脚本所在的文件夹
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 图片路径整合
IMAGES = {
    "OK": os.path.join(BASE_DIR, 'okgzc.png'),
    "READY": os.path.join(BASE_DIR, 'ready.png'),
    "END": os.path.join(BASE_DIR, 'end.png'),
    "BACK": os.path.join(BASE_DIR, 'back.png')
}

# 默认识别阈值（如果识别不到，可以尝试调低到 0.6）
THRESHOLD = 0.5
# ===========================================

def smart_click(image_path, name="按钮", timeout=30, threshold=THRESHOLD, click=True):
    """
    使用 OpenCV 进行强化识别。
    click=True: 找到后点击中心点。
    click=False: 仅作为检测使用，不点击。
    """
    print(f"正在寻找 [{name}]...", end="", flush=True)
    
    # 以灰度模式读取模板
    template = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if template is None:
        print(f" -> [错误] 找不到图片文件: {image_path}")
        return False
    
    tw, th = template.shape[::-1]
    start_time = time.time()

    while time.time() - start_time < timeout:
        # 获取屏幕截图并转为灰度
        screenshot = pyautogui.screenshot()
        screen_np = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        screen_gray = cv2.cvtColor(screen_np, cv2.COLOR_BGR2GRAY)

        # 执行模板匹配
        res = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)

        # 实时打印匹配度，方便你排查缩放问题
        if max_val >= threshold:
            if click:
                center_x = max_loc[0] + tw // 2
                center_y = max_loc[1] + th // 2
                pyautogui.click(center_x, center_y)
                print(f" -> [OK] 匹配度: {max_val:.2f} 已点击")
            else:
                print(f" -> [OK] 检测到目标 (匹配度: {max_val:.2f})")
            return True
        
        time.sleep(0.1) # 避免过渡占用 CPU
    
    print(f" -> [失败] 超时未找到 (最高匹配度: {max_val:.2f})")
    return False

def start_farm():
    print("--- GBF OpenCV 强化版脚本启动 ---")
    print("提示：如果匹配度低于 0.7 导致无法触发，请微调代码中的 THRESHOLD")
    time.sleep(2)
    
    loop_count = 0
    try:
        while True:
            loop_count += 1
            print(f"\n===== 正在执行第 {loop_count} 轮循环 =====")

            # 1. 点击 OK 进入副本
            smart_click(IMAGES["OK"], "OK确认", timeout=15)

            # 2. 寻找 READY 按钮并点击
            # 加长超时时间，因为进本加载较慢
            if smart_click(IMAGES["READY"], "READY", timeout=60):
                
                # 3. 等待战斗开始（识别到 END/Player Turn）
                # 注意：这里我们只检测它出现，不一定要点它
                print("等待加载至我的回合...")
                if smart_click(IMAGES["END"], "PLAYER TURN", timeout=30, click=False):
                    
                    # 4. 执行刷新流程（Back 两次）
                    print("检测到回合开始，准备执行刷新...")
                    time.sleep(0.2)
                    if smart_click(IMAGES["BACK"], "第一次 Back", timeout=15):
                        time.sleep(1.3) # 这里的延迟是为了确保页面反应过来
                        smart_click(IMAGES["BACK"], "第二次 Back", timeout=10)
            
            print(f"第 {loop_count} 轮流程结束。")
            time.sleep(2)

    except pyautogui.FailSafeException:
        print("\n[安全退出] 检测到鼠标移至左上角。")
    except KeyboardInterrupt:
        print("\n[手动停止] 脚本已关闭。")

if __name__ == "__main__":
    start_farm()
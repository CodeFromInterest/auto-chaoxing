import tkinter as tk
import winreg
from tkinter import scrolledtext
import time
import threading
import pyautogui
import autoConfirm
import pym_correct


class WizardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("学习通自动挂课（电脑端）")
        self.root.geometry("800x600")

        # 创建一个容器，用于放置页面
        self.content_frame = tk.Frame(self.root)
        self.content_frame.pack(expand=True, fill="both", padx=10, pady=10)

        # 底部按钮框架
        self.button_frame = tk.Frame(self.root)
        self.button_frame.pack(fill="x", padx=10, pady=5)

        self.next_btn = tk.Button(self.button_frame, text="下一步", command=self.next_page)
        self.next_btn.pack(side="right", padx=5)

        self.prev_btn = tk.Button(self.button_frame, text="上一步", command=self.prev_page)
        self.prev_btn.pack(side="right", padx=5)

        # 创建5个页面（Frame），并设计各自的控件
        self.pages = []
        self.create_page1()
        self.create_page2()
        self.create_page3()
        self.create_page4()
        self.create_page5()
        # 当前页面索引
        self.current_page = 0
        self.show_page(0)  # 显示第一页

        self.thread_control = ThreadControl()
        self.page3_data = {}
        self.scale_data = {}

    def create_page1(self):
        """第一页：只有一个标签"""
        page = tk.Frame(self.content_frame, bg="#f0f0f0")
        label = tk.Label(page, text="欢迎您使用学习通自动授权软件", font=("宋体", 30))
        label.pack(pady=10,ipady=60)
        label1 = tk.Label(page, text="使用前提示：", font=("黑体", 25), fg="blue")
        label1.pack(pady=5)
        label2 = tk.Label(page,
                          text="本软件需要搭配学习通油猴脚本和手机端学习通自动授权来使用，仅供研究学习，严禁违法使用。",
                          wraplength=600, justify="left", font=("宋体", 20), fg="red"
                          )
        label2.pack(pady=10)
        self.pages.append(page)

    def create_page2(self):
        page = tk.Frame(self.content_frame, bg="#e0e0e0")
        label = tk.Label(page, text="请按提示进行操作", font=("宋体", 30) ,fg="red")
        label.pack(pady=10)

        st_tips = scrolledtext.ScrolledText(page, wrap="word", height=12, fg="blue", font=("Noto Serif CJK SC Black", 15))
        st_tips.pack(pady=10, fill="both", expand=False)

        def on_enter():
            # 每次进入页面时清空文本框
            st_tips.delete(1.0, tk.END)
            # 禁用“下一步”按钮，防止重复点击
            self.next_btn.config(state="disabled")

            # 定义更新文本框的函数（将在主线程中调用）
            def update_text(msg):
                st_tips.insert(tk.END, msg + "\n")
                st_tips.see(tk.END)  # 自动滚动到底部

            # 在线程中执行定位任务
            def thread_task():
                # 自定义输出函数：通过 after 将更新任务调度到主线程
                def output_func(msg):
                    self.root.after(0, update_text, msg)

                # 调用 location，传入自定义的输出函数
                scale = location(output_func)
                self.scale_data = scale
                # 定位完成后，重新启用“下一步”按钮（但仅在当前页面仍是第二页时才启用）
                def enable_next():
                    if self.current_page == 1:  # 第二页索引为1
                        self.next_btn.config(state="normal")
                    # 如果已经离开了第二页，就无需启用（页面切换时会自动设置状态）

                self.root.after(0, enable_next)

            # 启动后台线程（设为守护线程，避免程序退出时卡住）
            threading.Thread(target=thread_task, daemon=True).start()

        page.on_enter = on_enter
        self.pages.append(page)

    def create_page3(self):
        page = tk.Frame(self.content_frame, bg="#d0d0d0")
        label_title_p3 = tk.Label(page, text="配  置  信  息", fg="red", font=("宋体", 30))
        label_title_p3.pack(pady=30)

        fields = {
            "ip": "手机局域网IP地址：",
            "port": "端口：",
            "str": "识别字符串1：",
            "char": "识别字符串2：",
            "itv": "监测时间间隔"
        }
        # 定义默认值
        defaults = {
            "ip": "192.168.1.100",
            "port": "8888",
            "str": "采集人脸信息",
            "char": "人脸信息采集",
            "itv": "10"
        }
        self.page3_vars = {}

        for key, label_text in fields.items():
            label = tk.Label(page, text=label_text, font=("Noto Serif CJK SC Black", 12))
            label.pack(pady=0)

            var = tk.StringVar(value=defaults[key])  # 直接从字典取值
            entry = tk.Entry(page, textvariable=var, font=("Noto Serif CJK SC Black", 12))
            entry.pack(pady=3)
            self.page3_vars[key] = var

        self.pages.append(page)

    def create_page4(self):
        page = tk.Frame(self.content_frame, bg="#e0e0e0")
        label_envir_chk = tk.Label(page, text="软件运行环境检查", font=("宋体", 30) , fg = "red")
        label_envir_chk.pack(pady=30)

        st = scrolledtext.ScrolledText(page, wrap="word", height=15, width=50, font=("Noto Serif CJK SC Black", 15))
        st.pack(fill="both", expand=True)
        st.insert("end", f"开始检查软件运行环境……\n")

        def on_enter():
            self.next_btn.config(state="disabled")
            num = 0
            apps = get_installed_software()
            for app in apps:
                if "Tesseract" in app['Name']:
                    break
                else:
                    num = num + 1
            if len(apps) != num:
                st.insert("end", f"环境检查完成，可以正常运行\n" ,'pass')
                # self.next_btn.config(state="normal")
                st.configure(state="disabled")
                st.tag_config("pass", foreground="green")
                self.next_btn.config(state="normal" if self.current_page < len(self.pages) - 1 else "disabled")
            else :
                st.insert("end", f"环境检查完成，缺少Tesseract\n" ,'warning')
                st.tag_config("warning", foreground="red")
                st.configure(state="disabled")
        page.on_enter = on_enter
        self.pages.append(page)

    def create_page5(self):
        page = tk.Frame(self.content_frame, bg="#e0e0e0")
        label_run_mon = tk.Label(page, text="运行状态监控", font=("宋体", 35), fg="red")
        label_run_mon.pack(pady=5)
        button_line = tk.Frame(page, bg="#e0e0e0", width=400, height=12)
        button_line.pack(pady=2, expand=True)
        log_label_room = tk.Frame(page, bg="#e0e0e0", width=400, height=15)
        log_label_room.pack(pady=2, expand=True)
        log_area = tk.Frame(page, bg="#e0e0e0", width=400, height=200)
        log_area.pack(pady=2, expand=True)
        run_mon_pym = tk.Label(log_label_room, text="PYM运行状态监控", font=("Noto Serif CJK SC Black", 15), fg="black")
        run_mon_pym.pack(side="left", padx=100, pady=0, expand=True, fill="y")
        run_mon_ac = tk.Label(log_label_room, text="自动确认运行状态监控", font=("Noto Serif CJK SC Black", 15), fg="black")
        run_mon_ac.pack(side="left", padx=100, pady=0, expand=True, fill="y")
        pym_log = scrolledtext.ScrolledText(log_area, wrap="word", height=30, width=50)
        pym_log.pack(side="left", fill="none", expand=True, padx=10)
        auto_confirm_log = scrolledtext.ScrolledText(log_area, wrap="word", height=30, width=50)
        auto_confirm_log.pack(side="left", fill="none", expand=True, padx=10)

        def on_enter():

            def update_text_log(log,msg):
                log.insert(tk.END, msg + "\n")
                log.see(tk.END)  # 自动滚动到底部
            def output_for_log(log,msg):
                self.root.after(0, update_text_log, log, msg)

            # 清除按钮框架中的旧按钮
            for widget in button_line.winfo_children():
                widget.destroy()
            # 创建运行按钮
            button_run = tk.Button(
                button_line, text="运行", font=("宋体", 12), fg="black", width=4,
                command=lambda:self.thread_control.run_ac_and_pym(
                    self.page3_data["char"],
                    self.page3_data["str"],
                    self.page3_data["ip"],
                    int(self.page3_data["port"]),
                    int(self.page3_data["itv"]),
                    self.scale_data,
                    lambda msg:output_for_log(auto_confirm_log,msg),
                    lambda msg:output_for_log(pym_log, msg)
                )
            )
            button_run.pack(side = "left", padx=20)
            # 创建停止按钮
            button_stop = tk.Button(button_line, text="停止", font=("宋体", 12), fg="black", width=4,
                                    command=self.thread_control.stop_ac_and_pym
                                    )
            button_stop.pack(side = "left", padx=20)

        page.on_enter = on_enter
        self.pages.append(page)


    def show_page(self, index):
        if self.current_page == 3:
            self.page3_data = {key: var.get() for key, var in self.page3_vars.items()}
            print("第三页数据已保存：", self.page3_data)

        # if self.current_page == 4:
        # 隐藏所有页面，显示指定索引的页面
        for page in self.pages:
            page.pack_forget()  # 隐藏所有页面
        current_page = self.pages[index]
        current_page.pack(expand=True, fill="both")# 显示当前页面
        # 更新按钮状态
        self.prev_btn.config(state="normal" if index > 0 else "disabled")
        self.next_btn.config(text="确认" if index == 2 else "下一步")
        self.next_btn.config(state="normal" if index < len(self.pages)-1 else "disabled")
        # self.next_btn.config(state="disabled" if index == 3 else "normal")

        # 调用当前页面的 on_enter 方法（如果存在）
        if hasattr(current_page, 'on_enter') and callable(current_page.on_enter):
            current_page.on_enter()

    def next_page(self):
        if self.current_page < len(self.pages) - 1:
            self.current_page += 1
            self.show_page(self.current_page)


    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.show_page(self.current_page)
            
class ThreadControl:
    def run_ac_and_pym(self, char, string, ip, port, interval, scale_data, output1=print, output2=print):
        pym_correct.TARGET_CHAR = char
        pym_correct.TARGET_STR = string
        pym_correct.PHONE_IP = ip
        pym_correct.PHONE_PORT = port
        pym_correct.CHECK_INTERVAL = interval

        self.stop_event = threading.Event()
        self.thread_ac = threading.Thread(target=autoConfirm.check_screen_char,
                                          args=(self.stop_event,
                                                scale_data["x"],
                                                scale_data["y"],
                                                scale_data["w"],
                                                scale_data["h"],
                                                output1
                                                ),
                                          daemon=True)
        self.thread_pym = threading.Thread(target=pym_correct.check_screen_char,
                                           args=(self.stop_event,scale_data,output2),
                                           daemon=True)
        self.thread_ac.start()
        self.thread_pym.start()

    def stop_ac_and_pym(self):
        self.stop_event.set()  # 发送退出信号
        # time.sleep(5)
        # time.sleep(30)
        # print("线程是否存活？", self.thread_ac.is_alive())
        # self.thread_ac.join()  # 等待线程结束
        # self.thread_pym.join()

    # def get_value(self,entry_ip,entry_port, entry_str, entry_cha, entry_itv):
    #     self.ip = entry_ip.get()
    #     self.port = entry_port.get()
    #     self.str = entry_str.get()
    #     self.cha = entry_cha.get
    #     self.itv_chk = entry_itv.get

def get_installed_software():
    """
    通过读取Windows注册表，获取已安装软件列表。
    返回一个包含软件信息的字典列表。
    """
    software_list = []

    # 定义需要检查的注册表路径
    registry_paths = [
        # 64位系统上的64位程序信息
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
        # 64位系统上的32位程序信息
        r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
        # 当前用户安装的程序信息（通常权限较低，无需管理员）
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    ]

    # 对应的根键
    hkeys = [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]

    # 遍历所有根键和路径组合
    for hkey in hkeys:
        for path in registry_paths:
            try:
                # 尝试打开根键下的指定路径
                with winreg.OpenKey(hkey, path) as key:
                    # 获取该键下子键的数量
                    num_subkeys = winreg.QueryInfoKey(key)[0]

                    # 遍历每一个子键
                    for i in range(num_subkeys):
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            subkey_path = f"{path}\\{subkey_name}"
                            subkey = winreg.OpenKey(hkey, subkey_path)

                            # 尝试读取几个关键字段
                            try:
                                name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                            except FileNotFoundError:
                                # 如果没有DisplayName，这个条目可能不是一个有效的软件，跳过
                                continue

                            # 获取版本号（可能不存在）
                            try:
                                version = winreg.QueryValueEx(subkey, "DisplayVersion")[0]
                            except FileNotFoundError:
                                version = "N/A"

                            # 获取发布商（可能不存在）
                            try:
                                publisher = winreg.QueryValueEx(subkey, "Publisher")[0]
                            except FileNotFoundError:
                                publisher = "N/A"

                            # 将信息添加到列表
                            software_list.append({
                                'Name': name,
                                'Version': version,
                                'Publisher': publisher
                            })

                            subkey.Close()
                        except (WindowsError, FileNotFoundError):
                            # 跳过无法访问的项
                            continue
            except FileNotFoundError:
                # 如果整个路径不存在，则跳过
                continue

    # 去重并排序（可能存在重复项）
    unique_software = { (item['Name'], item['Version'], item['Publisher']): item for item in software_list }.values()
    return sorted(unique_software, key=lambda x: x['Name'])

def location(output_func=print):
    scale = {"x": 0, "y": 0, "w": 0, "h": 0}
    output_func("将鼠标移动到目标区域左上角，4秒后获取坐标...")
    time.sleep(4)
    x1, y1 = pyautogui.position()
    output_func(f"左上角: ({x1}, {y1})")

    output_func("将鼠标移动到目标区域右下角，4秒后获取坐标...")
    time.sleep(4)
    x2, y2 = pyautogui.position()
    output_func(f"右下角: ({x2}, {y2})")

    width = x2 - x1
    height = y2 - y1
    output_func(f"区域: ({x1}, {y1}, {width}, {height})")
    output_func(f"请点击\"下一步\"")


    scale["x"] = x1
    scale["y"] = y1
    scale["w"] = width
    scale["h"] = height
    return scale

if __name__ == "__main__":
    root = tk.Tk()
    app = WizardApp(root)
    root.mainloop()
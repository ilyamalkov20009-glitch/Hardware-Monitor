import os
import platform
import socket
import time
import tkinter as tk
from tkinter import ttk

import psutil

UPDATE_MS = 1000 


def format_bytes(value):
    for unit in ("Б", "КБ", "МБ", "ГБ", "ТБ"):
        if value < 1024:
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} ПБ"


def format_uptime(seconds):
    seconds = int(seconds)
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes = seconds // 60
    return f"{days}д {hours}ч {minutes}м"


class MonitorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hardware Monitor")
        self.geometry("520x640")
        self.resizable(False, False)

        self.last_net = psutil.net_io_counters()
        self.last_time = time.time()

        psutil.cpu_percent(interval=None)

        self.create_widgets()
        self.update_data()


    def create_card(self, title):
        frame = ttk.LabelFrame(self, text=title, padding=10)
        frame.pack(fill="x", padx=12, pady=6)

        percent_label = ttk.Label(frame, text="0 %", font=("Segoe UI", 16, "bold"))
        percent_label.pack(anchor="w")

        bar = ttk.Progressbar(frame, maximum=100, length=480)
        bar.pack(fill="x", pady=4)

        info_label = ttk.Label(frame, text="")
        info_label.pack(anchor="w")

        return percent_label, bar, info_label

    def create_widgets(self):
        self.cpu_percent, self.cpu_bar, self.cpu_info = self.create_card("Процессор (CPU)")
        self.ram_percent, self.ram_bar, self.ram_info = self.create_card("Оперативная память (RAM)")
        self.disk_percent, self.disk_bar, self.disk_info = self.create_card("Диск")

        net_frame = ttk.LabelFrame(self, text="Сеть", padding=10)
        net_frame.pack(fill="x", padx=12, pady=6)
        self.net_down = ttk.Label(net_frame, text="Загрузка: 0 Б/с", font=("Segoe UI", 12))
        self.net_down.pack(anchor="w")
        self.net_up = ttk.Label(net_frame, text="Отдача: 0 Б/с", font=("Segoe UI", 12))
        self.net_up.pack(anchor="w")

        sys_frame = ttk.LabelFrame(self, text="Система", padding=10)
        sys_frame.pack(fill="x", padx=12, pady=6)
        ttk.Label(sys_frame, text=f"Компьютер: {socket.gethostname()}").pack(anchor="w")
        ttk.Label(sys_frame, text=f"ОС: {platform.system()} {platform.release()}").pack(anchor="w")
        self.uptime_label = ttk.Label(sys_frame, text="Время работы: ...")
        self.uptime_label.pack(anchor="w")


    def update_cpu(self):
        value = psutil.cpu_percent(interval=None)
        self.cpu_percent.config(text=f"{value:.0f} %")
        self.cpu_bar["value"] = value
        self.cpu_info.config(
            text=f"Ядер: {psutil.cpu_count(logical=False)} физических, "
                 f"{psutil.cpu_count()} логических"
        )

    def update_ram(self):
        mem = psutil.virtual_memory()
        self.ram_percent.config(text=f"{mem.percent:.0f} %")
        self.ram_bar["value"] = mem.percent
        self.ram_info.config(
            text=f"Занято: {format_bytes(mem.used)} из {format_bytes(mem.total)}, "
                 f"свободно: {format_bytes(mem.available)}"
        )

    def update_disk(self):
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        self.disk_percent.config(text=f"{disk.percent:.0f} %")
        self.disk_bar["value"] = disk.percent
        self.disk_info.config(
            text=f"Всего: {format_bytes(disk.total)}, свободно: {format_bytes(disk.free)}"
        )

    def update_network(self):
        now = time.time()
        net = psutil.net_io_counters()
        elapsed = now - self.last_time
        if elapsed > 0:
            down = (net.bytes_recv - self.last_net.bytes_recv) / elapsed
            up = (net.bytes_sent - self.last_net.bytes_sent) / elapsed
            self.net_down.config(text=f"Загрузка: {format_bytes(down)}/с")
            self.net_up.config(text=f"Отдача: {format_bytes(up)}/с")
        self.last_net = net
        self.last_time = now

    def update_system(self):
        uptime = time.time() - psutil.boot_time()
        self.uptime_label.config(text=f"Время работы: {format_uptime(uptime)}")

    def update_data(self):
        self.update_cpu()
        self.update_ram()
        self.update_disk()
        self.update_network()
        self.update_system()
        self.after(UPDATE_MS, self.update_data)


if __name__ == "__main__":
    app = MonitorApp()
    app.mainloop()
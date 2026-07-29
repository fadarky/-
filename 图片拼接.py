from PIL import Image
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

class IconGridTool:
    def __init__(self, root):
        self.root = root
        self.root.title("PNG图标九宫格/十六宫格拼接工具")
        self.root.geometry("650x480")

        # 路径变量
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        # 宫格 3=九宫格  4=十六宫格
        self.grid_mode = tk.IntVar(value=3)
        # 尺寸默认值（正方形基准尺寸）
        self.icon_size = tk.StringVar(value="256")

        self.create_ui()

    def create_ui(self):
        # 1. 图标源文件夹
        frame1 = ttk.Frame(self.root, padding=10)
        frame1.pack(fill=tk.X)
        ttk.Label(frame1, text="图标文件夹：", width=12).pack(side=tk.LEFT)
        ttk.Entry(frame1, textvariable=self.input_path).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(frame1, text="选择文件夹", command=self.select_input).pack(side=tk.LEFT)

        # 2. 输出保存文件夹
        frame2 = ttk.Frame(self.root, padding=10)
        frame2.pack(fill=tk.X)
        ttk.Label(frame2, text="输出文件夹：", width=12).pack(side=tk.LEFT)
        ttk.Entry(frame2, textvariable=self.output_path).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(frame2, text="选择文件夹", command=self.select_output).pack(side=tk.LEFT)

        # 3. 宫格选择
        frame3 = ttk.Frame(self.root, padding=10)
        frame3.pack(fill=tk.X)
        ttk.Label(frame3, text="拼接模式：", width=12).pack(side=tk.LEFT)
        ttk.Radiobutton(frame3, text="九宫格 (3×3)", variable=self.grid_mode, value=3).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(frame3, text="十六宫格 (4×4)", variable=self.grid_mode, value=4).pack(side=tk.LEFT, padx=10)

        # 4. 图标基准尺寸（最长边适配尺寸）
        frame4 = ttk.Frame(self.root, padding=10)
        frame4.pack(fill=tk.X)
        ttk.Label(frame4, text="最长边尺寸：", width=12).pack(side=tk.LEFT)
        ttk.Entry(frame4, textvariable=self.icon_size, width=10).pack(side=tk.LEFT, padx=3)
        ttk.Label(frame4, text="(正方形基准，自动等比缩放)").pack(side=tk.LEFT)

        # 5. 开始按钮
        frame5 = ttk.Frame(self.root, padding=10)
        frame5.pack(fill=tk.X)
        ttk.Button(frame5, text="开始批量拼接", command=self.start_merge).pack()

        # 6. 日志输出
        frame6 = ttk.Frame(self.root, padding=10)
        frame6.pack(fill=tk.BOTH, expand=True)
        ttk.Label(frame6, text="运行日志：").pack(anchor=tk.W)
        self.log_text = tk.Text(frame6, height=12)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def log(self, msg):
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.root.update()

    def select_input(self):
        path = filedialog.askdirectory(title="选择PNG图标所在文件夹")
        if path:
            self.input_path.set(path)

    def select_output(self):
        path = filedialog.askdirectory(title="选择拼接图保存文件夹")
        if path:
            self.output_path.set(path)

    def start_merge(self):
        # 校验参数
        in_dir = self.input_path.get().strip()
        out_dir = self.output_path.get().strip()
        grid_num = self.grid_mode.get()

        try:
            target_size = int(self.icon_size.get())  # 最长边目标尺寸（如256）
        except:
            messagebox.showerror("错误", "尺寸必须为数字！")
            return

        if not os.path.isdir(in_dir):
            messagebox.showerror("错误", "请选择有效的图标文件夹！")
            return
        if not os.path.isdir(out_dir):
            messagebox.showerror("错误", "请选择有效的输出文件夹！")
            return

        # 读取png文件
        self.log_text.delete(1.0, tk.END)
        self.log("开始扫描PNG文件...")
        file_list = sorted([
            f for f in os.listdir(in_dir)
            if f.lower().endswith(".png")
        ])
        if not file_list:
            self.log("未找到任何PNG图片！")
            messagebox.showwarning("提示", "目标文件夹无PNG文件")
            return

        per_page = grid_num * grid_num
        total_page = (len(file_list) + per_page - 1) // per_page
        self.log(f"共读取 {len(file_list)} 个PNG | 单页 {grid_num}×{grid_num} | 最长边适配 {target_size}px")
        self.log(f"预计生成 {total_page} 张拼接图")

        # 逐页拼接
        for page in range(total_page):
            start = page * per_page
            end = start + per_page
            curr_files = file_list[start:end]

            # 新建透明画布
            canvas_w = grid_num * target_size
            canvas_h = grid_num * target_size
            canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))

            for idx, name in enumerate(curr_files):
                # 计算宫格坐标
                row = idx // grid_num
                col = idx % grid_num
                cell_x = col * target_size  # 格子左上角X
                cell_y = row * target_size  # 格子左上角Y

                img_path = os.path.join(in_dir, name)
                try:
                    with Image.open(img_path).convert("RGBA") as img:
                        orig_w, orig_h = img.size
                        
                        # ===================== 核心：等比缩放逻辑 =====================
                        # 按最长边匹配目标尺寸，等比缩放（不变形）
                        scale = target_size / max(orig_w, orig_h)
                        new_w = int(orig_w * scale)
                        new_h = int(orig_h * scale)
                        # 高质量缩放
                        img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                        
                        # 计算居中粘贴坐标（在宫格内自动居中）
                        paste_x = cell_x + (target_size - new_w) // 2
                        paste_y = cell_y + (target_size - new_h) // 2
                        # =================================================================
                        
                        canvas.paste(img_resized, (paste_x, paste_y), mask=img_resized)
                except Exception as e:
                    self.log(f"⚠️ 跳过损坏文件：{name}")

            save_name = f"宫格拼接_{page+1}.png"
            save_full = os.path.join(out_dir, save_name)
            canvas.save(save_full)
            self.log(f"✅ 已生成：{save_name}")

        self.log("\n🎉 —————— 全部拼接完成 ——————")
        messagebox.showinfo("完成", "图标宫格拼接全部完成！")

if __name__ == "__main__":
    root = tk.Tk()
    app = IconGridTool(root)
    root.mainloop()
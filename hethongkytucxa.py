# Test chỉnh sửa để tạo commit version mới

import tkinter as tk
from tkinter import messagebox, ttk, Menu, filedialog
import pyodbc
from PIL import Image, ImageTk
import datetime
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import qrcode
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import io

# Encoding UTF-8
if sys.stdout.encoding != 'UTF-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Kết nối SQL Server


def connect_db():
    try:
        conn = pyodbc.connect(
            'DRIVER={ODBC Driver 17 for SQL Server};'
            'SERVER=DESKTOP-3G92M40\\SQLEXPRESS;'
            'DATABASE=QuanLyKyTucXa;'
            'Trusted_Connection=yes;'
        )
        return conn
    except Exception as e:
        messagebox.showerror("Lỗi", f"Kết nối DB thất bại: {e}")
        return None


class App:

    def __init__(self, root):
        self.root = root
        self.root.title("HỆ THỐNG QUẢN LÝ KÝ TÚC XÁ - ĐẠI HỌC HẢI PHÒNG")
        self.root.geometry("1500x900")
        self.root.minsize(1200, 700)
        self.center_window(1500, 900)
        self.root.state('zoomed')  # Mở toàn màn hình (rất đẹp khi demo)

        # ======================= MÀU SẮC ĐẸP - CHỦ ĐỀ XANH NGỌC =======================
        self.colors = {
            'primary': '#2c3e50',    # Xanh than (menu, tiêu đề)
            'secondary': '#34495e',
            'accent': '#1abc9c',     # Xanh ngọc chủ đạo (rất đẹp!)
            'success': '#16a085',
            'danger': '#e74c3c',
            'warning': '#f39c12',
            'info': '#3498db',
            'light': '#ecf0f1',
            'dark': '#2c3e50',
            'bg': '#f4f7fa',         # Nền chính (xám xanh nhạt cực dễ chịu)
            'card': '#ffffff',
            'border': '#dfe6e9'
        }

        # Nền gradient đẹp (từ xanh nhạt xuống trắng)
        self.main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Thêm hiệu ứng gradient nền (rất sang!)
        self.canvas_bg = tk.Canvas(self.main_frame, highlightthickness=0)
        self.canvas_bg.place(relwidth=1, relheight=1)
        # Tạo gradient nền đẹp
        self.canvas_bg.create_rectangle(
            0, 0, 2000, 900, fill="#e8f4f8", outline="", tag="bg1")
        self.canvas_bg.create_rectangle(
            0, 0, 2000, 450, fill="#f4f9fc", outline="", tag="bg2")

        # Đưa 2 hình này xuống dưới cùng (phải có tag!)
        self.canvas_bg.lower("bg1")
        self.canvas_bg.lower("bg2")

        self.setup_fonts()
        self.current_user = None
        self.role = None
        self.current_masv = None

        self.create_menu_bar()
        self.show_login()

    def setup_fonts(self):
        try:
            self.default_font = ("Arial", 10)
            self.title_font = ("Arial", 16, "bold")
            self.heading_font = ("Arial", 14, "bold")
            self.normal_font = ("Arial", 10)
            self.root.option_add("*Font", self.default_font)
        except:
            pass

    def center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_menu_bar(self):
        self.menu_bar = Menu(self.root, bg="#2c3e50",
                             fg="white", font=self.normal_font)
        self.root.config(menu=self.menu_bar)

    def update_menu_bar(self):
        self.menu_bar.delete(0, 'end')

        if self.role == 'admin':
            # Menu Admin

            management_menu = Menu(
                self.menu_bar, tearoff=0, bg="#34495e", fg="white")

            # === Menu Hệ Thống ===
            system_menu = Menu(management_menu, tearoff=0,
                               bg="#34495e", fg="white")
            system_menu.add_command(
                label="Thêm Admin", command=self.them_admin)
            system_menu.add_command(
                label="Xuất Báo Cáo PDF", command=self.xuat_bao_cao_pdf)
            system_menu.add_separator()
            system_menu.add_command(
                label="⚙️ Cấu Hình Hệ Thống (Tiền phòng, v.v.)",
                command=self.cau_hinh_he_thong)
            management_menu.add_cascade(label="Hệ Thống", menu=system_menu)

            # === Menu Phòng & Thiết Bị ===
            room_menu = Menu(management_menu, tearoff=0,
                             bg="#34495e", fg="white")
            room_menu.add_command(label="Cập Nhật Phòng",
                                  command=self.capnhat_phong)
            room_menu.add_command(label="Quản Lý Thiết Bị",
                                  command=self.quanly_thietbi)
            room_menu.add_command(label="⭐ Yêu Cầu Sửa Chữa",
                                  command=self.quan_ly_yeu_cau_sua_chua)
            management_menu.add_cascade(
                label="Phòng & Thiết Bị", menu=room_menu)

            # === Menu Sinh Viên ===
            student_menu = Menu(management_menu, tearoff=0,
                                bg="#34495e", fg="white")
            student_menu.add_command(
                label="Thêm Sinh Viên", command=self.them_sinhvien)
            student_menu.add_command(
                label="⭐ Tìm Kiếm Nâng Cao", command=self.tim_kiem_nang_cao)
            student_menu.add_command(
                label="Xem Thông Tin SV", command=self.xem_thongtin_sv_admin)
            management_menu.add_cascade(label="Sinh Viên", menu=student_menu)

            # === Menu Tài Chính ===
            finance_menu = Menu(management_menu, tearoff=0,
                                bg="#34495e", fg="white")
            finance_menu.add_command(
                label="Tạo Hóa Đơn Tiền Phòng Tháng Này (Tự Động)",
                command=self.tao_hoa_don_tu_dong_thang_moi)
            finance_menu.add_command(
                label="Lập Hóa Đơn", command=self.lap_hoadon)
            finance_menu.add_command(
                label="⭐ Dashboard Thống Kê", command=self.dashboard_thong_ke)
            finance_menu.add_command(
                label="⭐ Biểu Đồ Doanh Thu", command=self.bieu_do_doanh_thu)
            finance_menu.add_command(
                label="⭐ Xuất Excel", command=self.xuat_excel)
            management_menu.add_cascade(label="Tài Chính", menu=finance_menu)

            self.menu_bar.add_cascade(label="Quản Lý", menu=management_menu)

        elif self.role == 'sinhvien':
            student_menu = Menu(self.menu_bar, tearoff=0,
                                bg="#34495e", fg="white")
            student_menu.add_command(
                label="Thông Tin Cá Nhân", command=self.xem_thongtin)
            student_menu.add_command(
                label="⭐ Bạn Cùng Phòng", command=self.xem_ban_cung_phong)
            student_menu.add_command(
                label="Đăng Ký & Trả Phòng", command=self.tracuu_dangky_tra_phong_sv)
            student_menu.add_command(
                label="⭐ Yêu Cầu Sửa Chữa", command=self.gui_yeu_cau_sua_chua)
            student_menu.add_command(
                label="⭐ Thời Gian Ở & Hóa Đơn Tháng Này", command=self.xem_thoigian_hoadon_thang)
            student_menu.add_command(
                label="⭐ Thanh Toán QR Code", command=self.thanhtoan_qr_code)
            student_menu.add_command(
                label="Lịch Sử Thanh Toán", command=self.lich_su_thanh_toan)
            self.menu_bar.add_cascade(label="Sinh Viên", menu=student_menu)

        account_menu = Menu(self.menu_bar, tearoff=0, bg="#34495e", fg="white")
        account_menu.add_command(label="Đổi Mật Khẩu",
                                 command=self.doi_mat_khau)
        account_menu.add_separator()
        account_menu.add_command(label="Đăng Xuất", command=self.logout)
        self.menu_bar.add_cascade(label="Tài Khoản", menu=account_menu)

    def show_login(self):
        self.clear_frame()

        # Ảnh nền (giữ lại nếu bạn có, hoặc dùng màu gradient)
        try:
            bg_image = Image.open(r"d:\visual code\myproject\anhkt.png")
            bg_image = bg_image.resize(
                (self.root.winfo_screenwidth(), self.root.winfo_screenheight()))
            self.bg_photo = ImageTk.PhotoImage(bg_image)
            bg_label = tk.Label(self.main_frame, image=self.bg_photo)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except:
            pass  # Nếu không load được ảnh thì dùng gradient

        # Container login giữa màn hình
        login_frame = tk.Frame(
            self.main_frame, bg='white', relief='flat', bd=0)
        login_frame.place(relx=0.5, rely=0.5, anchor='center',
                          width=480, height=580)

        # Thêm viền bo tròn + bóng (rất hiện đại)
        login_frame.config(highlightbackground="#1abc9c", highlightthickness=4)
        tk.Canvas(login_frame, bg="#1abc9c", highlightthickness=0).place(
            x=0, y=0, width=480, height=80)

        # Logo + tiêu đề
        tk.Label(login_frame, text="KTX", font=("Arial", 36, "bold"),
                 fg="white", bg="#1abc9c").place(x=40, y=20)
        tk.Label(login_frame, text="Đại Học Hải Phòng", font=(
            "Arial", 14), fg="white", bg="#1abc9c").place(x=150, y=35)

        tk.Label(login_frame, text="Đăng Nhập Hệ Thống", font=(
            "Arial", 18, "bold"), fg="#2c3e50", bg="white").place(x=140, y=100)

        # Form
        tk.Label(login_frame, text="Tên đăng nhập", font=(
            "Arial", 11), fg="#7f8c8d", bg="white").place(x=80, y=180)
        self.username_entry = tk.Entry(login_frame, font=(
            "Arial", 12), relief="flat", bg="#f1f3f4", width=35)
        self.username_entry.place(x=80, y=210, height=45)

        tk.Label(login_frame, text="Mật khẩu", font=("Arial", 11),
                 fg="#7f8c8d", bg="white").place(x=80, y=270)
        self.password_entry = tk.Entry(login_frame, show="•", font=(
            "Arial", 12), relief="flat", bg="#f1f3f4", width=35)
        self.password_entry.place(x=80, y=300, height=45)
        self.password_entry.bind('<Return>', lambda e: self.login())

        # Nút đăng nhập đẹp
        btn_login = tk.Button(login_frame, text="ĐĂNG NHẬP", font=("Arial", 14, "bold"),
                              bg="#1abc9c", fg="white", relief="flat", cursor="hand2",
                              command=self.login, height=2, width=30)
        btn_login.place(x=80, y=400)

        # Hiệu ứng hover cho nút
        def on_enter(e): btn_login['bg'] = '#16a085'
        def on_leave(e): btn_login['bg'] = '#1abc9c'
        btn_login.bind("<Enter>", on_enter)
        btn_login.bind("<Leave>", on_leave)

        self.username_entry.focus()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ!")
            return

        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT UserID, Role FROM Users WHERE Username=? AND Password=?",
                               (username, password))
                user = cursor.fetchone()
                if user:
                    self.current_user = user[0]
                    self.role = user[1].strip()

                    if self.role == 'sinhvien':
                        cursor.execute(
                            "SELECT MaSV FROM SinhVien WHERE UserID=?", (self.current_user,))
                        sv = cursor.fetchone()
                        if sv:
                            self.current_masv = sv[0]

                    messagebox.showinfo(
                        "Thành công", f"Chào mừng! Vai trò: {self.role}")
                    self.update_menu_bar()
                    self.show_welcome()
                else:
                    messagebox.showerror(
                        "Lỗi", "Sai tên đăng nhập hoặc mật khẩu!")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Lỗi đăng nhập: {e}")
            finally:
                conn.close()

    def logout(self):
        self.current_user = None
        self.role = None
        self.current_masv = None
        self.update_menu_bar()
        self.show_login()

    def show_welcome(self):
        self.clear_frame()

        # Header đẹp
        header = tk.Frame(self.main_frame, bg="#1abc9c", height=120)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(header, text="HỆ THỐNG QUẢN LÝ KÝ TÚC XÁ", font=("Arial", 28, "bold"),
                 fg="white", bg="#1abc9c").pack(pady=30)

        role_text = "QUẢN TRỊ VIÊN" if self.role == 'admin' else "SINH VIÊN"
        color = "#e74c3c" if self.role == 'admin' else "#3498db"

        tk.Label(self.main_frame, text=f"Xin chào! Bạn là: {role_text}",
                 font=("Arial", 22, "bold"), fg=color, bg=self.colors['bg']).pack(pady=30)

        # Thêm icon chào mừng
        tk.Label(self.main_frame, text="Chào mừng bạn đã quay lại!", font=("Arial", 16),
                 fg="#2c3e50", bg=self.colors['bg']).pack(pady=10)

    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def create_scrollable_treeview(self, parent, columns, column_widths=None, height=15):
        frame = tk.Frame(parent, bg="white", relief="flat", bd=2)
        # ← DÒNG QUAN TRỌNG NHẤT (phải có)
        frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # Style đẹp cho Treeview
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background="white", fieldbackground="white",
                        rowheight=35, font=("Arial", 10))
        style.configure("Treeview.Heading", background="#1abc9c", foreground="white",
                        font=("Arial", 11, "bold"))
        style.map('Treeview', background=[('selected', '#1abc9c')])

        tree = ttk.Treeview(frame, columns=columns,
                            show="headings", height=height, style="Treeview")

        for i, col in enumerate(columns):
            width = column_widths[i] if column_widths and i < len(
                column_widths) else 130
            tree.heading(col, text=col, anchor='center')
            tree.column(col, width=width, anchor='center')

        # Màu xen kẽ dòng
        tree.tag_configure('oddrow', background='#f8fdfc')
        tree.tag_configure('evenrow', background='white')

        v_scrollbar = ttk.Scrollbar(
            frame, orient="vertical", command=tree.yview)
        h_scrollbar = ttk.Scrollbar(
            frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=v_scrollbar.set,
                       xscrollcommand=h_scrollbar.set)

        # Đặt Treeview và scrollbar vào frame
        # ← DÙNG grid thay vì pack
        tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")      # ← grid
        h_scrollbar.grid(row=1, column=0, sticky="ew")      # ← grid

        # Cho phép frame co giãn đúng cách
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        return tree

    # ========== TÍNH NĂNG 1: TÌM KIẾM NÂNG CAO ==========
    def tim_kiem_nang_cao(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="🔍 TÌM KIẾM NÂNG CAO",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        search_frame = tk.LabelFrame(self.main_frame, text="Tùy Chọn Tìm Kiếm",
                                     font=self.heading_font, bg="#f0f8ff", padx=20, pady=15)
        search_frame.pack(fill=tk.X, padx=10, pady=5)

        # Tìm theo
        tk.Label(search_frame, text="Tìm theo:", bg="#f0f8ff").grid(
            row=0, column=0, padx=5, pady=5)
        search_type = ttk.Combobox(search_frame, values=["Mã SV", "Họ Tên", "Phòng", "SĐT"],
                                   state='readonly', width=15)
        search_type.grid(row=0, column=1, padx=5, pady=5)
        search_type.set("Mã SV")

        tk.Label(search_frame, text="Từ khóa:", bg="#f0f8ff").grid(
            row=0, column=2, padx=5, pady=5)
        keyword_entry = tk.Entry(search_frame, width=30)
        keyword_entry.grid(row=0, column=3, padx=5, pady=5)

        # Lọc trạng thái
        tk.Label(search_frame, text="Trạng thái phòng:",
                 bg="#f0f8ff").grid(row=1, column=0, padx=5, pady=5)
        status_filter = ttk.Combobox(search_frame, values=["Tất cả", "Có phòng", "Chưa có phòng"],
                                     state='readonly', width=15)
        status_filter.grid(row=1, column=1, padx=5, pady=5)
        status_filter.set("Tất cả")

        # Kết quả
        result_frame = tk.LabelFrame(self.main_frame, text="Kết Quả Tìm Kiếm",
                                     font=self.heading_font, bg="#f0f8ff", padx=10, pady=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ["Mã SV", "Họ Tên", "Phòng",
                   "Địa Chỉ", "SĐT", "Số HĐ Chưa TT"]
        tree = self.create_scrollable_treeview(
            result_frame, columns, [80, 180, 80, 200, 100, 120])

        def search():
            for item in tree.get_children():
                tree.delete(item)

            search_by = search_type.get()
            keyword = keyword_entry.get().strip()
            status = status_filter.get()

            conn = connect_db()
            if conn:
                cursor = conn.cursor()

                query = """
                    SELECT sv.MaSV, sv.HoTen, sv.Phong, sv.DiaChi, sv.SoDienThoai,
                           (SELECT COUNT(*) FROM HoaDon WHERE MaSV = sv.MaSV AND TrangThai = N'Chưa thanh toán') AS SoHD
                    FROM SinhVien sv
                    WHERE 1=1
                """

                if keyword:
                    if search_by == "Mã SV":
                        query += f" AND sv.MaSV LIKE N'%{keyword}%'"
                    elif search_by == "Họ Tên":
                        query += f" AND sv.HoTen LIKE N'%{keyword}%'"
                    elif search_by == "Phòng":
                        query += f" AND sv.Phong LIKE N'%{keyword}%'"
                    elif search_by == "SĐT":
                        query += f" AND sv.SoDienThoai LIKE N'%{keyword}%'"

                if status == "Có phòng":
                    query += " AND sv.Phong IS NOT NULL"
                elif status == "Chưa có phòng":
                    query += " AND sv.Phong IS NULL"

                cursor.execute(query)
                results = cursor.fetchall()

                for i, row in enumerate(results):
                    values = [str(v).strip() if v else "" for v in row]
                    tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                    tree.insert("", "end", values=values, tags=(tag,))

                tk.Label(result_frame, text=f"Tìm thấy {len(results)} kết quả",
                         font=("Arial", 10, "italic"), fg="green", bg="#f0f8ff").pack()

                conn.close()

        tk.Button(search_frame, text="🔍 Tìm Kiếm", bg="#3498db", fg="white",
                  font=("Arial", 10, "bold"), width=15, command=search).grid(row=1, column=2, padx=5)

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    # ========== TÍNH NĂNG 2: XEM BẠN CÙNG PHÒNG ==========
    def xem_ban_cung_phong(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="👥 BẠN CÙNG PHÒNG",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        conn = connect_db()
        if conn and self.current_masv:
            cursor = conn.cursor()

            # Lấy phòng hiện tại
            cursor.execute(
                "SELECT Phong, HoTen FROM SinhVien WHERE MaSV=?", (self.current_masv,))
            result = cursor.fetchone()

            if result and result[0]:
                phong = result[0]
                ten_ban = result[1]

                info_frame = tk.Frame(
                    self.main_frame, bg="white", relief="raised", bd=2, padx=20, pady=15)
                info_frame.pack(pady=10)

                tk.Label(info_frame, text=f"🏠 Phòng của bạn: {phong}",
                         font=("Arial", 14, "bold"), fg="#e74c3c", bg="white").pack()
                tk.Label(info_frame, text=f"👤 Họ tên bạn: {ten_ban}",
                         font=("Arial", 12), fg="#2c3e50", bg="white").pack()

                # Danh sách bạn cùng phòng
                list_frame = tk.LabelFrame(self.main_frame, text="Danh Sách Bạn Cùng Phòng",
                                           font=self.heading_font, bg="#f0f8ff", padx=10, pady=10)
                list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

                columns = ["Mã SV", "Họ Tên", "SĐT", "Địa Chỉ"]
                tree = self.create_scrollable_treeview(
                    list_frame, columns, [100, 200, 120, 250])

                cursor.execute("""
                    SELECT MaSV, HoTen, SoDienThoai, DiaChi 
                    FROM SinhVien 
                    WHERE Phong=? AND MaSV != ?
                    ORDER BY HoTen
                """, (phong, self.current_masv))

                roommates = cursor.fetchall()
                for i, row in enumerate(roommates):
                    values = [str(v).strip() if v else "" for v in row]
                    tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                    tree.insert("", "end", values=values, tags=(tag,))

                if len(roommates) == 0:
                    tk.Label(list_frame, text="Bạn đang ở một mình trong phòng! 😊",
                             font=("Arial", 12, "italic"), fg="#7f8c8d", bg="#f0f8ff").pack(pady=20)
                else:
                    tk.Label(list_frame, text=f"Tổng cộng: {len(roommates)} bạn cùng phòng",
                             font=("Arial", 11, "bold"), fg="green", bg="#f0f8ff").pack(pady=5)

            else:
                tk.Label(self.main_frame, text="⚠️ Bạn chưa đăng ký phòng nào!",
                         font=("Arial", 16, "bold"), fg="#e74c3c", bg="#f0f8ff").pack(pady=50)

            conn.close()

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    # ========== TÍNH NĂNG 3: YÊU CẦU SỬA CHỮA ==========
    def gui_yeu_cau_sua_chua(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="🔧 GỬI YÊU CẦU SỬA CHỮA",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        form_frame = tk.Frame(self.main_frame, bg="white",
                              relief="raised", bd=2, padx=30, pady=20)
        form_frame.pack(pady=20)

        tk.Label(form_frame, text="Mô tả vấn đề:", font=("Arial", 11, "bold"),
                 bg="white").grid(row=0, column=0, padx=10, pady=10, sticky='nw')

        mota_text = tk.Text(form_frame, width=50, height=8, font=("Arial", 10))
        mota_text.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Loại thiết bị:", bg="white").grid(
            row=1, column=0, padx=10, pady=5, sticky='w')
        loai_combo = ttk.Combobox(form_frame, values=["Điều hòa", "Quạt", "Bóng đèn", "Ổ cắm", "Cửa/Khóa", "Khác"],
                                  state='readonly', width=20)
        loai_combo.grid(row=1, column=1, padx=10, pady=5, sticky='w')
        loai_combo.set("Khác")

        tk.Label(form_frame, text="Mức độ:", bg="white").grid(
            row=2, column=0, padx=10, pady=5, sticky='w')
        mucdo_combo = ttk.Combobox(form_frame, values=["Thấp", "Trung bình", "Cao", "Khẩn cấp"],
                                   state='readonly', width=20)
        mucdo_combo.grid(row=2, column=1, padx=10, pady=5, sticky='w')
        mucdo_combo.set("Trung bình")

        def gui_yeu_cau():
            mota = mota_text.get("1.0", tk.END).strip()
            loai = loai_combo.get()
            mucdo = mucdo_combo.get()

            if not mota:
                messagebox.showerror("Lỗi", "Vui lòng mô tả vấn đề!")
                return

            conn = connect_db()
            if conn and self.current_masv:
                cursor = conn.cursor()
                try:
                    # Tạo bảng YeuCauSuaChua nếu chưa có
                    cursor.execute("""
                        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='YeuCauSuaChua' AND xtype='U')
                        CREATE TABLE YeuCauSuaChua (
                            MaYeuCau INT IDENTITY(1,1) PRIMARY KEY,
                            MaSV NVARCHAR(20),
                            MoTa NVARCHAR(500),
                            LoaiThietBi NVARCHAR(50),
                            MucDo NVARCHAR(20),
                            TrangThai NVARCHAR(50) DEFAULT N'Chờ xử lý',
                            NgayGui DATETIME DEFAULT GETDATE(),
                            NgayXuLy DATETIME NULL
                        )
                    """)

                    cursor.execute("""
                        INSERT INTO YeuCauSuaChua (MaSV, MoTa, LoaiThietBi, MucDo, TrangThai, NgayGui)
                        VALUES (?, ?, ?, ?, N'Chờ xử lý', GETDATE())
                    """, (self.current_masv, mota, loai, mucdo))

                    conn.commit()
                    messagebox.showinfo(
                        "Thành công", "Đã gửi yêu cầu sửa chữa!\nBộ phận kỹ thuật sẽ xử lý sớm nhất.")
                    self.show_welcome()

                    # Gửi email thông báo (giả lập)
                    self.gui_email_thong_bao(
                        self.current_masv, "yeu_cau_sua_chua", mota)

                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Lỗi", f"Lỗi khi gửi yêu cầu: {e}")
                finally:
                    conn.close()

        tk.Button(form_frame, text="📤 Gửi Yêu Cầu", bg="#27ae60", fg="white",
                  font=("Arial", 11, "bold"), width=20, command=gui_yeu_cau).grid(row=3, column=1, pady=15)

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def quan_ly_yeu_cau_sua_chua(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="🔧 QUẢN LÝ YÊU CẦU SỬA CHỮA",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        container = tk.Frame(self.main_frame, bg="#f0f8ff")
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # ==== Danh sách yêu cầu ====
        list_frame = tk.LabelFrame(container, text="Danh Sách Yêu Cầu",
                                   font=self.heading_font, bg="#f0f8ff", padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ["Mã YC", "Mã SV", "Loại TB",
                   "Mô tả", "Mức độ", "Trạng thái", "Ngày gửi"]

        inner_frame = tk.Frame(list_frame, bg="white")
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        tree = ttk.Treeview(inner_frame, columns=columns,
                            show="headings", height=10)
        widths = [60, 80, 100, 200, 80, 100, 100]
        for i, col in enumerate(columns):
            tree.heading(col, text=col, anchor='center')
            tree.column(col, width=widths[i], anchor='center')

        tree.tag_configure('oddrow', background='#f8fdfc')
        tree.tag_configure('evenrow', background='white')

        v_scroll = ttk.Scrollbar(
            inner_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=v_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")

        inner_frame.grid_rowconfigure(0, weight=1)
        inner_frame.grid_columnconfigure(0, weight=1)

        def load_yeu_cau():
            for item in tree.get_children():
                tree.delete(item)
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        SELECT MaYeuCau, MaSV, LoaiThietBi, MoTa, MucDo, TrangThai, NgayGui
                        FROM YeuCauSuaChua
                        ORDER BY CASE WHEN TrangThai = N'Chờ xử lý' THEN 0 ELSE 1 END, NgayGui DESC
                    """)
                    for i, row in enumerate(cursor.fetchall()):
                        values = list(row)
                        if values[6]:
                            values[6] = values[6].strftime("%d/%m/%Y")
                        values[3] = values[3][:50] + \
                            "..." if len(str(values[3])) > 50 else values[3]
                        tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                        tree.insert("", "end", values=values, tags=(tag,))
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Lỗi tải dữ liệu: {e}")
                finally:
                    conn.close()

        # ==== Form cập nhật ====
        action_frame = tk.Frame(container, bg="#f0f8ff")
        action_frame.pack(pady=10, fill=tk.X)

        tk.Label(action_frame, text="Mã YC:", bg="#f0f8ff").grid(
            row=0, column=0, padx=5)
        mayc_entry = tk.Entry(action_frame, width=10)
        mayc_entry.grid(row=0, column=1, padx=5)

        tk.Label(action_frame, text="Trạng thái:",
                 bg="#f0f8ff").grid(row=0, column=2, padx=5)
        status_combo = ttk.Combobox(action_frame, values=["Chờ xử lý", "Đang xử lý", "Hoàn thành", "Hủy"],
                                    state='readonly', width=15)
        status_combo.grid(row=0, column=3, padx=5)
        status_combo.set("Đang xử lý")

        def cap_nhat_trang_thai():
            mayc = mayc_entry.get().strip()
            status = status_combo.get()

            if not mayc:
                messagebox.showerror("Lỗi", "Vui lòng nhập Mã YC!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        UPDATE YeuCauSuaChua 
                        SET TrangThai = ?, NgayXuLy = CASE WHEN ? IN (N'Hoàn thành', N'Hủy') THEN GETDATE() ELSE NULL END
                        WHERE MaYeuCau = ?
                    """, (status, status, mayc))

                    if cursor.rowcount > 0:
                        conn.commit()
                        messagebox.showinfo(
                            "Thành công", f"Đã cập nhật trạng thái YC #{mayc}")
                        load_yeu_cau()
                        mayc_entry.delete(0, tk.END)
                    else:
                        messagebox.showerror("Lỗi", "Không tìm thấy yêu cầu!")
                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Lỗi", f"Lỗi: {e}")
                finally:
                    conn.close()

        # ==== Các nút ====
        btn_frame = tk.Frame(container, bg="#f0f8ff")
        btn_frame.pack(pady=10, fill=tk.X)

        buttons = [
            ("🔄 Làm Mới", "#3498db", load_yeu_cau),
            ("✅ Cập Nhật", "#27ae60", cap_nhat_trang_thai),
            ("⬅ Quay Lại", "#95a5a6", self.show_welcome)
        ]

        for text, color, cmd in buttons:
            tk.Button(btn_frame, text=text, bg=color, fg="white",
                      font=("Arial", 11, "bold"), width=14, height=2,
                      command=cmd, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=8)

        load_yeu_cau()

    # ========== TÍNH NĂNG 4: BIỂU ĐỒ DOANH THU ==========
    def bieu_do_doanh_thu(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="📊 BIỂU ĐỒ DOANH THU THEO THÁNG",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT YEAR(NgayLap) as Nam, MONTH(NgayLap) as Thang, SUM(SoTien) as DoanhThu
                FROM HoaDon
                WHERE TrangThai = N'Đã thanh toán'
                GROUP BY YEAR(NgayLap), MONTH(NgayLap)
                ORDER BY Nam DESC, Thang DESC
            """)

            data = cursor.fetchall()[:12]  # 12 tháng gần nhất
            conn.close()

            if data:
                months = [f"{row[1]}/{row[0]}" for row in reversed(data)]
                revenues = [float(row[2]) for row in reversed(data)]

                # Tạo biểu đồ
                fig, ax = plt.subplots(figsize=(10, 6))
                bars = ax.bar(months, revenues, color='#3498db',
                              edgecolor='#2c3e50', linewidth=1.5)

                # Thêm giá trị trên cột
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                            f'{int(height/1000)}K',
                            ha='center', va='bottom', fontsize=9, fontweight='bold')

                ax.set_xlabel('Tháng/Năm', fontsize=12, fontweight='bold')
                ax.set_ylabel('Doanh thu (VNĐ)',
                              fontsize=12, fontweight='bold')
                ax.set_title('Biểu đồ doanh thu 12 tháng gần nhất',
                             fontsize=14, fontweight='bold', pad=20)
                ax.grid(axis='y', alpha=0.3, linestyle='--')
                plt.xticks(rotation=45, ha='right')
                plt.tight_layout()

                # Hiển thị trong Tkinter
                canvas_frame = tk.Frame(self.main_frame, bg="white")
                canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                canvas = FigureCanvasTkAgg(fig, canvas_frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

                # Thống kê
                stats_frame = tk.Frame(
                    self.main_frame, bg="white", relief="raised", bd=2, padx=20, pady=10)
                stats_frame.pack(fill=tk.X, padx=20, pady=10)

                total = sum(revenues)
                avg = total / len(revenues)
                max_rev = max(revenues)
                max_month = months[revenues.index(max_rev)]

                tk.Label(stats_frame, text=f"📈 Tổng doanh thu: {total:,.0f} VNĐ",
                         font=("Arial", 11, "bold"), fg="#27ae60", bg="white").pack(side="left", padx=20)
                tk.Label(stats_frame, text=f"📊 Trung bình: {avg:,.0f} VNĐ/tháng",
                         font=("Arial", 11), fg="#3498db", bg="white").pack(side="left", padx=20)
                tk.Label(stats_frame, text=f"🏆 Cao nhất: {max_rev:,.0f} VNĐ ({max_month})",
                         font=("Arial", 11), fg="#e74c3c", bg="white").pack(side="left", padx=20)
            else:
                tk.Label(self.main_frame, text="Chưa có dữ liệu doanh thu!",
                         font=("Arial", 14), fg="#e74c3c", bg="#f0f8ff").pack(pady=50)

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    # ========== TÍNH NĂNG 5: DASHBOARD THỐNG KÊ ==========
    def dashboard_thong_ke(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="📊 DASHBOARD THỐNG KÊ TỔNG QUAN",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        conn = connect_db()
        if conn:
            cursor = conn.cursor()

            # Lấy dữ liệu thống kê
            cursor.execute("SELECT COUNT(*) FROM SinhVien")
            total_sv = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM SinhVien WHERE Phong IS NOT NULL")
            sv_co_phong = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM Phong WHERE TrangThai = N'Trống' AND SoNguoiHienTai < SucChua")
            phong_trong = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM HoaDon WHERE TrangThai = N'Chưa thanh toán'")
            hd_chua_tt = cursor.fetchone()[0]

            cursor.execute(
                "SELECT SUM(SoTien) FROM HoaDon WHERE TrangThai = N'Đã thanh toán'")
            doanh_thu = cursor.fetchone()[0] or 0

            cursor.execute(
                "SELECT COUNT(*) FROM ThietBi WHERE TrangThai = N'Hỏng'")
            tb_hong = cursor.fetchone()[0]

            try:
                cursor.execute(
                    "SELECT COUNT(*) FROM YeuCauSuaChua WHERE TrangThai = N'Chờ xử lý'")
                yc_cho = cursor.fetchone()[0]
            except:
                yc_cho = 0

            conn.close()

            # Hiển thị cards
            cards_frame = tk.Frame(self.main_frame, bg="#f0f8ff")
            cards_frame.pack(fill=tk.X, padx=20, pady=10)

            stats_data = [
                ("👥 Tổng SV", total_sv, "#3498db", f"Có phòng: {sv_co_phong}"),
                ("🏠 Phòng trống", phong_trong, "#27ae60", "Có thể đăng ký"),
                ("💰 Doanh thu", f"{doanh_thu/1000000:.1f}M",
                 "#2ecc71", "Đã thanh toán"),
                ("📄 HĐ chưa TT", hd_chua_tt, "#e74c3c", "Cần thu"),
                ("🔧 TB hỏng", tb_hong, "#f39c12", "Cần sửa"),
                ("⚠️ YC chờ", yc_cho, "#9b59b6", "Chưa xử lý")
            ]

            for i, (title, value, color, subtitle) in enumerate(stats_data):
                card = tk.Frame(cards_frame, bg=color, relief="raised", bd=3)
                card.grid(row=i//3, column=i %
                          3, padx=10, pady=10, sticky="nsew")

                tk.Label(card, text=str(value), font=("Arial", 32, "bold"),
                         fg="white", bg=color).pack(pady=(15, 5))
                tk.Label(card, text=title, font=("Arial", 12, "bold"),
                         fg="white", bg=color).pack()
                tk.Label(card, text=subtitle, font=("Arial", 9),
                         fg="white", bg=color).pack(pady=(0, 15))

                cards_frame.grid_columnconfigure(i % 3, weight=1)

            # Biểu đồ tròn tỷ lệ lấp đầy
            chart_frame = tk.Frame(
                self.main_frame, bg="white", relief="raised", bd=2)
            chart_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

            # Biểu đồ 1: Tỷ lệ SV có phòng
            sizes1 = [sv_co_phong, total_sv - sv_co_phong]
            labels1 = ['Có phòng', 'Chưa có phòng']
            colors1 = ['#27ae60', '#e74c3c']
            explode1 = (0.1, 0)

            ax1.pie(sizes1, explode=explode1, labels=labels1, colors=colors1,
                    autopct='%1.1f%%', shadow=True, startangle=90)
            ax1.set_title('Tỷ lệ sinh viên có phòng',
                          fontweight='bold', fontsize=12)

            # Biểu đồ 2: Trạng thái hóa đơn
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT TrangThai, COUNT(*) 
                    FROM HoaDon 
                    GROUP BY TrangThai
                """)
                hd_data = cursor.fetchall()
                conn.close()

                if hd_data:
                    labels2 = [row[0].strip() for row in hd_data]
                    sizes2 = [row[1] for row in hd_data]
                    colors2 = ['#27ae60', '#e74c3c']

                    ax2.pie(sizes2, labels=labels2, colors=colors2,
                            autopct='%1.1f%%', shadow=True, startangle=90)
                    ax2.set_title('Trạng thái hóa đơn',
                                  fontweight='bold', fontsize=12)

            plt.tight_layout()

            canvas = FigureCanvasTkAgg(fig, chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    # ========== TÍNH NĂNG 7: XUẤT EXCEL ==========
    def xuat_excel(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Lưu file Excel"
        )

        if not file_path:
            return

        try:
            conn = connect_db()
            if conn:
                # Đọc dữ liệu từ DB
                df_sinhvien = pd.read_sql("""
                    SELECT sv.MaSV, sv.HoTen, sv.Phong, sv.DiaChi, sv.SoDienThoai,
                           (SELECT COUNT(*) FROM HoaDon WHERE MaSV = sv.MaSV AND TrangThai = N'Chưa thanh toán') AS SoHDChuaTT
                    FROM SinhVien sv
                    ORDER BY sv.MaSV
                """, conn)

                df_phong = pd.read_sql("""
                    SELECT MaPhong, SoNguoiHienTai, SucChua, TrangThai
                    FROM Phong
                    ORDER BY MaPhong
                """, conn)

                df_hoadon = pd.read_sql("""
                    SELECT MaHoaDon, MaSV, LoaiHoaDon, SoTien, NgayLap, NgayThanhToan, TrangThai
                    FROM HoaDon
                    ORDER BY NgayLap DESC
                """, conn)

                df_thietbi = pd.read_sql("""
                    SELECT MaThietBi, TenThietBi, MaPhong, TrangThai
                    FROM ThietBi
                    ORDER BY MaPhong, MaThietBi
                """, conn)

                conn.close()

                # Ghi vào Excel
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    df_sinhvien.to_excel(
                        writer, sheet_name='Sinh Viên', index=False)
                    df_phong.to_excel(writer, sheet_name='Phòng', index=False)
                    df_hoadon.to_excel(
                        writer, sheet_name='Hóa Đơn', index=False)
                    df_thietbi.to_excel(
                        writer, sheet_name='Thiết Bị', index=False)

                messagebox.showinfo(
                    "Thành công", f"Đã xuất Excel thành công!\n{file_path}")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi xuất Excel: {e}")

    # ========== TÍNH NĂNG 8: THANH TOÁN QR CODE ==========
    def thanhtoan_qr_code(self):
        self.clear_frame()

        # Tạo canvas với scrollbar
        canvas = tk.Canvas(self.main_frame, bg="#f0f8ff")
        scrollbar = tk.Scrollbar(
            self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#f0f8ff")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Label(scrollable_frame, text="💳 THANH TOÁN QR CODE",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=15)

        # Container chính - chia 2 cột
        main_container = tk.Frame(scrollable_frame, bg="#f0f8ff")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # ==== CỘT TRÁI: Danh sách hóa đơn ====
        left_frame = tk.Frame(main_container, bg="#f0f8ff")
        left_frame.pack(side="left", fill=tk.BOTH, expand=True, padx=(0, 10))

        list_frame = tk.LabelFrame(left_frame, text="📋 Hóa Đơn Chưa Thanh Toán",
                                   font=self.heading_font, bg="#f0f8ff", padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ["Mã HĐ", "Loại hóa đơn", "Số tiền", "Ngày lập"]
        tree_frame = tk.Frame(list_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        tree = ttk.Treeview(tree_frame, columns=columns,
                            show="headings", height=12)

        for i, col in enumerate(columns):
            tree.heading(col, text=col)
            widths = [70, 180, 130, 100]
            tree.column(col, width=widths[i], anchor='center')

        v_scroll = ttk.Scrollbar(
            tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=v_scroll.set)

        tree.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")

        def load_hoadon():
            for item in tree.get_children():
                tree.delete(item)

            conn = connect_db()
            if conn and self.current_masv:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT MaHoaDon, LoaiHoaDon, SoTien, NgayLap 
                    FROM HoaDon 
                    WHERE MaSV=? AND TrangThai=N'Chưa thanh toán' 
                    ORDER BY NgayLap
                """, (self.current_masv,))

                for i, row in enumerate(cursor.fetchall()):
                    values = [
                        str(row[0]),
                        str(row[1]).strip(),
                        f"{row[2]:,} VNĐ",
                        row[3].strftime("%d/%m/%Y") if row[3] else ""
                    ]
                    tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                    tree.insert("", "end", values=values, tags=(tag,))

                conn.close()

        # Hướng dẫn
        guide_frame = tk.Frame(left_frame, bg="white",
                               relief="solid", bd=1, padx=15, pady=10)
        guide_frame.pack(fill=tk.X, pady=(10, 0))

        tk.Label(guide_frame, text="📖 Hướng Dẫn Thanh Toán",
                 font=("Arial", 11, "bold"), fg="#2c3e50", bg="white").pack(anchor='w')

        instructions = [
            "1️⃣ Nhập Mã Hóa Đơn vào ô bên phải",
            "2️⃣ Nhấn 'Tạo QR Code'",
            "3️⃣ Mở app ngân hàng và quét mã QR",
            "4️⃣ Xác nhận thanh toán trên app",
            "5️⃣ Quay lại và nhấn 'Xác Nhận Đã TT'"
        ]

        for inst in instructions:
            tk.Label(guide_frame, text=inst, font=("Arial", 9),
                     fg="#34495e", bg="white", anchor='w').pack(anchor='w', pady=2)

        # ==== CỘT PHẢI: Thanh toán QR ====
        right_frame = tk.Frame(main_container, bg="#f0f8ff")
        right_frame.pack(side="right", fill=tk.BOTH, expand=True, padx=(10, 0))

        pay_frame = tk.LabelFrame(right_frame, text="💳 Thanh Toán",
                                  font=self.heading_font, bg="white", padx=20, pady=15)
        pay_frame.pack(fill=tk.BOTH, expand=True)

        # Input mã hóa đơn
        input_container = tk.Frame(pay_frame, bg="white")
        input_container.pack(pady=(10, 20))

        tk.Label(input_container, text="Mã Hóa Đơn:", font=("Arial", 12, "bold"),
                 bg="white", fg="#2c3e50").grid(row=0, column=0, padx=10, pady=10, sticky='e')
        mahd_entry = tk.Entry(input_container, width=15, font=("Arial", 14),
                              relief="solid", bd=2, justify='center')
        mahd_entry.grid(row=0, column=1, padx=10, pady=10)

        # QR Code container
        qr_container = tk.Frame(pay_frame, bg="white",
                                width=350, height=350, relief="solid", bd=2)
        qr_container.pack(pady=15)
        qr_container.pack_propagate(False)

        qr_label = tk.Label(qr_container, bg="white", text="Nhập mã HĐ và nhấn\n'Tạo QR Code'",
                            font=("Arial", 12, "italic"), fg="#95a5a6")
        qr_label.place(relx=0.5, rely=0.5, anchor='center')

        # Info frame
        info_frame = tk.Frame(pay_frame, bg="white")
        info_frame.pack(pady=10, fill=tk.X)

        def tao_qr():
            mahd = mahd_entry.get().strip()
            if not mahd:
                messagebox.showerror("Lỗi", "Vui lòng nhập Mã Hóa Đơn!")
                mahd_entry.focus()
                return

            conn = connect_db()
            if conn and self.current_masv:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT SoTien, LoaiHoaDon 
                    FROM HoaDon 
                    WHERE MaHoaDon=? AND MaSV=? AND TrangThai=N'Chưa thanh toán'
                """, (mahd, self.current_masv))

                result = cursor.fetchone()
                conn.close()

                if result:
                    sotien = result[0]
                    loai = result[1]

                    # Tạo QR code
                    qr_data = f"KTX-PAY|HD:{mahd}|SV:{self.current_masv}|AMOUNT:{sotien}|TYPE:{loai}"
                    qr = qrcode.QRCode(
                        version=1,
                        error_correction=qrcode.constants.ERROR_CORRECT_L,
                        box_size=8,
                        border=2
                    )
                    qr.add_data(qr_data)
                    qr.make(fit=True)

                    img = qr.make_image(fill_color="black", back_color="white")
                    img = img.resize((330, 330), Image.Resampling.LANCZOS)

                    photo = ImageTk.PhotoImage(img)
                    qr_label.config(image=photo, text="")
                    qr_label.image = photo

                    # Xóa thông tin cũ
                    for widget in info_frame.winfo_children():
                        widget.destroy()

                    # Hiển thị thông tin
                    tk.Label(info_frame, text=f"💰 Số tiền: {sotien:,} VNĐ",
                             font=("Arial", 16, "bold"), fg="#e74c3c", bg="white").pack(pady=3)
                    tk.Label(info_frame, text=f"📝 {loai}",
                             font=("Arial", 12), fg="#2c3e50", bg="white").pack(pady=3)
                    tk.Label(info_frame, text="✅ Quét mã QR để thanh toán",
                             font=("Arial", 11, "italic"), fg="#27ae60", bg="white").pack(pady=5)

                else:
                    messagebox.showerror(
                        "Lỗi", "Hóa đơn không tồn tại hoặc đã thanh toán!")
                    mahd_entry.delete(0, tk.END)
                    mahd_entry.focus()

        def xac_nhan_thanh_toan():
            mahd = mahd_entry.get().strip()
            if not mahd:
                messagebox.showerror("Lỗi", "Vui lòng nhập Mã Hóa Đơn!")
                return

            result = messagebox.askyesno("Xác nhận",
                                         "✅ Bạn đã thanh toán thành công?\n\n"
                                         "Hệ thống sẽ cập nhật trạng thái hóa đơn.")

            if result:
                conn = connect_db()
                if conn:
                    cursor = conn.cursor()
                    try:
                        cursor.execute("""
                            UPDATE HoaDon 
                            SET TrangThai=N'Đã thanh toán', NgayThanhToan=GETDATE() 
                            WHERE MaHoaDon=? AND MaSV=?
                        """, (mahd, self.current_masv))

                        if cursor.rowcount > 0:
                            conn.commit()
                            messagebox.showinfo("Thành công",
                                                "✅ Thanh toán thành công!\n\n"
                                                "Cảm ơn bạn đã thanh toán đúng hạn.")
                            load_hoadon()
                            mahd_entry.delete(0, tk.END)
                            qr_label.config(
                                image='', text="Nhập mã HĐ và nhấn\n'Tạo QR Code'")
                            for widget in info_frame.winfo_children():
                                widget.destroy()

                            # Gửi email xác nhận
                            self.gui_email_thong_bao(
                                self.current_masv, "thanh_toan_thanh_cong", mahd)
                        else:
                            messagebox.showerror(
                                "Lỗi", "Hóa đơn không hợp lệ!")
                    except Exception as e:
                        conn.rollback()
                        messagebox.showerror("Lỗi", f"Lỗi: {e}")
                    finally:
                        conn.close()

        # Buttons
        btn_frame = tk.Frame(pay_frame, bg="white")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="📱 Tạo QR Code", bg="#3498db", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=tao_qr, cursor="hand2").pack(pady=5)
        tk.Button(btn_frame, text="✅ Xác Nhận Đã TT", bg="#27ae60", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=xac_nhan_thanh_toan, cursor="hand2").pack(pady=5)

        # Nút quay lại
        tk.Button(scrollable_frame, text="⬅ Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=20, height=2,
                  command=self.show_welcome, cursor="hand2").pack(pady=20)

        load_hoadon()

        # Cho phép cuộn bằng chuột
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # Focus vào input
        mahd_entry.focus()

    # ========== TÍNH NĂNG 9: GỬI EMAIL TỰ ĐỘNG ==========
    def gui_email_thong_bao(self, masv, loai, noi_dung=""):
        """Giả lập gửi email tự động (không thực sự gửi)"""
        try:
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT HoTen FROM SinhVien WHERE MaSV=?", (masv,))
                sv = cursor.fetchone()
                conn.close()

                if sv:
                    ten_sv = sv[0]

                    if loai == "yeu_cau_sua_chua":
                        tieu_de = "Đã nhận yêu cầu sửa chữa"
                        noi_dung_email = f"""
                        Kính gửi {ten_sv},
                        
                        Chúng tôi đã nhận được yêu cầu sửa chữa của bạn.
                        Nội dung: {noi_dung}
                        
                        Bộ phận kỹ thuật sẽ xử lý trong thời gian sớm nhất.
                        
                        Trân trọng,
                        Ban Quản lý KTX
                        """
                    elif loai == "thanh_toan_thanh_cong":
                        tieu_de = "Xác nhận thanh toán"
                        noi_dung_email = f"""
                        Kính gửi {ten_sv},
                        
                        Thanh toán hóa đơn #{noi_dung} đã thành công!
                        
                        Cảm ơn bạn đã thanh toán đúng hạn.
                        
                        Trân trọng,
                        Ban Quản lý KTX
                        """
                    elif loai == "hoa_don_moi":
                        tieu_de = "Thông báo hóa đơn mới"
                        noi_dung_email = f"""
                        Kính gửi {ten_sv},
                        
                        Bạn có hóa đơn mới cần thanh toán.
                        Mã hóa đơn: {noi_dung}
                        
                        Vui lòng thanh toán trước ngày 25 hàng tháng.
                        
                        Trân trọng,
                        Ban Quản lý KTX
                        """

                    # Giả lập gửi email (chỉ log)
                    print(f"\n=== EMAIL GỬI ĐẾN {masv} ===")
                    print(f"Tiêu đề: {tieu_de}")
                    print(f"Nội dung:\n{noi_dung_email}")
                    print("======================\n")

        except Exception as e:
            print(f"Lỗi gửi email: {e}")

    # ========== CÁC HÀM CŨ (GIỮ NGUYÊN) ==========
    def them_admin(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="THÊM ADMIN",
                 font=self.title_font, bg="#f0f8ff").pack(pady=20)

        form_frame = tk.Frame(self.main_frame, bg="#f0f8ff", padx=20, pady=20)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Username:", bg="#f0f8ff").grid(
            row=0, column=0, padx=10, pady=10, sticky='w')
        username_entry = tk.Entry(form_frame, width=30)
        username_entry.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(form_frame, text="Password:", bg="#f0f8ff").grid(
            row=1, column=0, padx=10, pady=10, sticky='w')
        password_entry = tk.Entry(form_frame, show="•", width=30)
        password_entry.grid(row=1, column=1, padx=10, pady=10)

        def submit():
            username = username_entry.get().strip()
            password = password_entry.get().strip()

            if not username or not password:
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("INSERT INTO Users (Username, Password, Role) VALUES (?, ?, 'admin')",
                                   (username, password))
                    conn.commit()
                    messagebox.showinfo("Thành công", "Thêm admin thành công!")
                    self.show_welcome()
                except:
                    messagebox.showerror("Lỗi", "Username đã tồn tại!")
                finally:
                    conn.close()

        tk.Button(self.main_frame, text="Thêm Admin", bg="#27ae60", fg="white",
                  width=15, command=submit).pack(pady=10)
        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def quanly_thietbi(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="QUẢN LÝ THIẾT BỊ",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        container = tk.Frame(self.main_frame, bg="#f0f8ff")
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # ==== Danh sách thiết bị ====
        tree_frame = tk.LabelFrame(container, text="Danh Sách Thiết Bị",
                                   font=self.heading_font, bg="#f0f8ff", padx=10, pady=10)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ["Mã TB", "Tên thiết bị", "Mã phòng", "Trạng thái"]

        inner_frame = tk.Frame(tree_frame, bg="white")
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        tree = ttk.Treeview(inner_frame, columns=columns,
                            show="headings", height=10)
        widths = [80, 250, 100, 120]
        for i, col in enumerate(columns):
            tree.heading(col, text=col, anchor='center')
            tree.column(col, width=widths[i], anchor='center')

        tree.tag_configure('oddrow', background='#f8fdfc')
        tree.tag_configure('evenrow', background='white')

        v_scroll = ttk.Scrollbar(
            inner_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=v_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")

        inner_frame.grid_rowconfigure(0, weight=1)
        inner_frame.grid_columnconfigure(0, weight=1)

        # ==== Form nhập liệu ====
        input_frame = tk.Frame(container, bg="#f0f8ff")
        input_frame.pack(fill=tk.X, pady=10)

        tk.Label(input_frame, text="Mã TB:", bg="#f0f8ff").grid(
            row=0, column=0, padx=5, pady=5)
        matb_entry = tk.Entry(input_frame, width=10, state='readonly')
        matb_entry.grid(row=1, column=0, padx=5, pady=2)

        tk.Label(input_frame, text="Tên thiết bị:", bg="#f0f8ff").grid(
            row=0, column=1, padx=5, pady=5)
        tentb_entry = tk.Entry(input_frame, width=30)
        tentb_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Mã phòng:", bg="#f0f8ff").grid(
            row=0, column=2, padx=5, pady=5)
        maphong_entry = tk.Entry(input_frame, width=15)
        maphong_entry.grid(row=1, column=2, padx=5, pady=2)

        tk.Label(input_frame, text="Trạng thái:", bg="#f0f8ff").grid(
            row=0, column=3, padx=5, pady=5)
        trangthai_combo = ttk.Combobox(input_frame, values=["Tốt", "Hỏng", "Đang sửa"],
                                       state='readonly', width=15)
        trangthai_combo.grid(row=1, column=3, padx=5, pady=2)
        trangthai_combo.set("Tốt")

        # ==== Các hàm xử lý ====
        def load_data():
            for item in tree.get_children():
                tree.delete(item)
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT MaThietBi, TenThietBi, MaPhong, TrangThai FROM ThietBi ORDER BY MaPhong, MaThietBi")
                for i, row in enumerate(cursor.fetchall()):
                    values = [
                        str(v).strip() if v is not None else "" for v in row]
                    tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                    tree.insert("", "end", values=values, tags=(tag,))
                conn.close()

        def clear_form():
            matb_entry.config(state='normal')
            matb_entry.delete(0, tk.END)
            matb_entry.config(state='readonly')
            tentb_entry.delete(0, tk.END)
            maphong_entry.delete(0, tk.END)
            trangthai_combo.set("Tốt")

        def on_select(event):
            selected = tree.focus()
            if selected:
                values = tree.item(selected, 'values')
                clear_form()
                matb_entry.config(state='normal')
                matb_entry.insert(0, values[0])
                matb_entry.config(state='readonly')
                tentb_entry.insert(0, values[1])
                maphong_entry.insert(0, values[2])
                trangthai_combo.set(values[3])

        def them_thietbi():
            tentb = tentb_entry.get().strip()
            maphong = maphong_entry.get().strip().upper()
            tt = trangthai_combo.get()

            if not tentb or not maphong:
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT MaPhong FROM Phong WHERE MaPhong=?", (maphong,))
                if not cursor.fetchone():
                    messagebox.showerror("Lỗi", "Phòng không tồn tại!")
                    conn.close()
                    return
                try:
                    cursor.execute("INSERT INTO ThietBi (TenThietBi, MaPhong, TrangThai) VALUES (?, ?, ?)",
                                   (tentb, maphong, tt))
                    conn.commit()
                    messagebox.showinfo(
                        "Thành công", "Thêm thiết bị thành công!")
                    load_data()
                    clear_form()
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Lỗi: {e}")
                finally:
                    conn.close()

        def sua_thietbi():
            matb = matb_entry.get()
            if not matb:
                messagebox.showerror("Lỗi", "Vui lòng chọn thiết bị cần sửa!")
                return

            tentb = tentb_entry.get().strip()
            maphong = maphong_entry.get().strip().upper()
            tt = trangthai_combo.get()

            if not tentb or not maphong:
                messagebox.showerror("Lỗi", "Thông tin không được để trống!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT MaPhong FROM Phong WHERE MaPhong=?", (maphong,))
                if not cursor.fetchone():
                    messagebox.showerror("Lỗi", "Phòng mới không tồn tại!")
                    conn.close()
                    return
                try:
                    cursor.execute("UPDATE ThietBi SET TenThietBi=?, MaPhong=?, TrangThai=? WHERE MaThietBi=?",
                                   (tentb, maphong, tt, matb))
                    conn.commit()
                    messagebox.showinfo("Thành công", "Cập nhật thành công!")
                    load_data()
                    clear_form()
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Lỗi: {e}")
                finally:
                    conn.close()

        def xoa_thietbi():
            matb = matb_entry.get()
            if not matb:
                messagebox.showerror("Lỗi", "Vui lòng chọn thiết bị cần xóa!")
                return

            if messagebox.askyesno("Xác nhận", "Bạn chắc chắn muốn xóa thiết bị này?"):
                conn = connect_db()
                if conn:
                    cursor = conn.cursor()
                    try:
                        cursor.execute(
                            "DELETE FROM ThietBi WHERE MaThietBi=?", (matb,))
                        conn.commit()
                        messagebox.showinfo("Thành công", "Xóa thành công!")
                        load_data()
                        clear_form()
                    except Exception as e:
                        messagebox.showerror("Lỗi", f"Lỗi: {e}")
                    finally:
                        conn.close()

        # ==== Các nút ====
        btn_frame = tk.Frame(container, bg="#f0f8ff")
        btn_frame.pack(pady=10, fill=tk.X)

        buttons = [
            ("🔄 Làm Mới", "#3498db", load_data),
            ("➕ Thêm", "#27ae60", them_thietbi),
            ("✏️ Sửa", "#f39c12", sua_thietbi),
            ("🗑️ Xóa", "#e74c3c", xoa_thietbi),
            ("⬅ Quay Lại", "#95a5a6", self.show_welcome),
        ]

        for text, color, cmd in buttons:
            tk.Button(btn_frame, text=text, bg=color, fg="white",
                      font=("Arial", 11, "bold"), width=14, height=2,
                      command=cmd, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=8)

        tree.bind('<<TreeviewSelect>>', on_select)
        load_data()

    def capnhat_phong(self):
        self.clear_frame()

        # Header
        tk.Label(self.main_frame, text="CẬP NHẬT PHÒNG",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=10)

        # Container chính
        container = tk.Frame(self.main_frame, bg="#f0f8ff")
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # ==== PHẦN TRÊN: Danh sách phòng (70% chiều cao) ====
        tree_frame = tk.LabelFrame(container, text="Danh Sách Phòng",
                                   font=self.heading_font, bg="#f0f8ff", padx=10, pady=10)
        # ← expand=True để chiếm không gian
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ["Mã Phòng", "Số người hiện tại", "Sức chứa", "Trạng thái"]

        # Tạo frame cho tree (KHÔNG dùng create_scrollable_treeview)
        inner_frame = tk.Frame(tree_frame, bg="white")
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        tree = ttk.Treeview(inner_frame, columns=columns,
                            show="headings", height=10)
        for i, col in enumerate(columns):
            widths = [120, 140, 100, 150]
            tree.heading(col, text=col, anchor='center')
            tree.column(col, width=widths[i], anchor='center')

        tree.tag_configure('oddrow', background='#f8fdfc')
        tree.tag_configure('evenrow', background='white')

        v_scroll = ttk.Scrollbar(
            inner_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=v_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")

        inner_frame.grid_rowconfigure(0, weight=1)
        inner_frame.grid_columnconfigure(0, weight=1)

        # ==== PHẦN GIỮA: Form nhập liệu (KHÔNG expand) ====
        input_frame = tk.Frame(container, bg="#f0f8ff")
        input_frame.pack(fill=tk.X, pady=10)  # ← fill=X nhưng KHÔNG expand

        tk.Label(input_frame, text="Mã Phòng:", bg="#f0f8ff").grid(
            row=0, column=0, padx=5, pady=5)
        maphong_entry = tk.Entry(input_frame, width=15)
        maphong_entry.grid(row=1, column=0, padx=5, pady=2)

        tk.Label(input_frame, text="Sức chứa:", bg="#f0f8ff").grid(
            row=0, column=1, padx=5, pady=5)
        succhua_entry = tk.Entry(input_frame, width=15)
        succhua_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Trạng thái:", bg="#f0f8ff").grid(
            row=0, column=2, padx=5, pady=5)
        trangthai_combo = ttk.Combobox(input_frame, width=15,
                                       values=["Trống", "Đầy", "Đang sửa chữa"], state='readonly')
        trangthai_combo.grid(row=1, column=2, padx=5, pady=2)
        trangthai_combo.set("Trống")

        # ==== CÁC HÀM XỬ LÝ ====
        def load_phong():
            for item in tree.get_children():
                tree.delete(item)
            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT MaPhong, SoNguoiHienTai, SucChua, TrangThai FROM Phong ORDER BY MaPhong")
                for i, row in enumerate(cursor.fetchall()):
                    values = [str(v) if v is not None else "" for v in row]
                    tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                    tree.insert("", "end", values=values, tags=(tag,))
                conn.close()

        def clear_entries():
            maphong_entry.delete(0, tk.END)
            succhua_entry.delete(0, tk.END)
            trangthai_combo.set("Trống")

        def on_select(event):
            selected = tree.focus()
            if selected:
                values = tree.item(selected, 'values')
                clear_entries()
                maphong_entry.insert(0, values[0])
                succhua_entry.insert(0, values[2])
                trangthai_combo.set(values[3])

        def them_phong():
            maphong = maphong_entry.get().strip().upper()
            try:
                succhua = int(succhua_entry.get().strip())
            except:
                messagebox.showerror("Lỗi", "Sức chứa phải là số!")
                return
            trangthai = trangthai_combo.get()

            if not maphong or succhua <= 0:
                messagebox.showerror(
                    "Lỗi", "Vui lòng nhập đầy đủ thông tin hợp lệ!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("INSERT INTO Phong (MaPhong, SoNguoiHienTai, SucChua, TrangThai) VALUES (?, 0, ?, ?)",
                                   (maphong, succhua, trangthai))
                    conn.commit()
                    messagebox.showinfo(
                        "Thành công", f"Thêm phòng {maphong} thành công!")
                    load_phong()
                    clear_entries()
                except:
                    messagebox.showerror("Lỗi", "Mã phòng đã tồn tại!")
                finally:
                    conn.close()

        def sua_phong():
            maphong = maphong_entry.get().strip().upper()
            if not maphong:
                messagebox.showerror("Lỗi", "Vui lòng chọn phòng cần sửa!")
                return
            try:
                succhua = int(succhua_entry.get().strip())
            except:
                messagebox.showerror("Lỗi", "Sức chứa phải là số!")
                return
            trangthai = trangthai_combo.get()

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("UPDATE Phong SET SucChua=?, TrangThai=? WHERE MaPhong=?",
                                   (succhua, trangthai, maphong))
                    conn.commit()
                    messagebox.showinfo(
                        "Thành công", f"Cập nhật phòng {maphong} thành công!")
                    load_phong()
                    clear_entries()
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Lỗi: {e}")
                finally:
                    conn.close()

        def xoa_phong():
            maphong = maphong_entry.get().strip().upper()
            if not maphong:
                messagebox.showerror("Lỗi", "Vui lòng chọn phòng cần xóa!")
                return

            if messagebox.askyesno("Xác nhận", f"Xóa phòng {maphong}?\n(Sẽ xóa cả thiết bị và cập nhật sinh viên)"):
                conn = connect_db()
                if conn:
                    cursor = conn.cursor()
                    try:
                        cursor.execute(
                            "UPDATE SinhVien SET Phong=NULL WHERE Phong=?", (maphong,))
                        cursor.execute(
                            "DELETE FROM Phong WHERE MaPhong=?", (maphong,))
                        conn.commit()
                        messagebox.showinfo(
                            "Thành công", f"Đã xóa phòng {maphong}!")
                        load_phong()
                        clear_entries()
                    except Exception as e:
                        conn.rollback()
                        messagebox.showerror("Lỗi", f"Lỗi: {e}")
                    finally:
                        conn.close()

        # ==== PHẦN DƯỚI: Các nút (KHÔNG expand) ====
        button_frame = tk.Frame(container, bg="#f0f8ff")
        button_frame.pack(pady=10, fill=tk.X)  # ← fill=X nhưng KHÔNG expand

        buttons = [
            ("🔄 Làm Mới", "#3498db", load_phong),
            ("➕ Thêm", "#27ae60", them_phong),
            ("✏️ Sửa", "#f39c12", sua_phong),
            ("🗑️ Xóa", "#e74c3c", xoa_phong),
            ("⬅ Quay Lại", "#95a5a6", self.show_welcome)
        ]

        for text, color, cmd in buttons:
            tk.Button(button_frame, text=text, bg=color, fg="white",
                      font=("Arial", 11, "bold"), width=14, height=2,
                      command=cmd, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=8)

        tree.bind('<<TreeviewSelect>>', on_select)
        load_phong()

    def them_sinhvien(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="THÊM SINH VIÊN",
                 font=self.title_font, bg="#f0f8ff").pack(pady=20)

        form_frame = tk.Frame(self.main_frame, bg="#f0f8ff")
        form_frame.pack(pady=10)

        fields = ["Mã SV:", "Họ Tên:", "Địa Chỉ:",
                  "SĐT:", "Username:", "Password:"]
        entries = {}

        for i, field in enumerate(fields):
            tk.Label(form_frame, text=field, bg="#f0f8ff").grid(
                row=i, column=0, padx=10, pady=8, sticky='w')
            entry = tk.Entry(form_frame, width=30,
                             show="•" if "Password" in field else "")
            entry.grid(row=i, column=1, padx=10, pady=8)
            entries[field.replace(':', '').strip()] = entry

        def submit():
            masv = entries["Mã SV"].get().strip()
            hoten = entries["Họ Tên"].get().strip()
            diachi = entries["Địa Chỉ"].get().strip()
            sdt = entries["SĐT"].get().strip()
            username = entries["Username"].get().strip()
            password = entries["Password"].get().strip()

            if not all([masv, hoten, diachi, sdt, username, password]):
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("INSERT INTO Users (Username, Password, Role) VALUES (?, ?, 'sinhvien')",
                                   (username, password))
                    userid = cursor.execute("SELECT @@IDENTITY").fetchone()[0]

                    cursor.execute("INSERT INTO SinhVien (MaSV, HoTen, DiaChi, SoDienThoai, UserID) VALUES (?, ?, ?, ?, ?)",
                                   (masv, hoten, diachi, sdt, userid))
                    conn.commit()
                    messagebox.showinfo(
                        "Thành công", f"Thêm sinh viên {hoten} thành công!")
                    self.show_welcome()
                except:
                    conn.rollback()
                    messagebox.showerror(
                        "Lỗi", "Mã SV hoặc Username đã tồn tại!")
                finally:
                    conn.close()

        tk.Button(self.main_frame, text="Thêm Sinh Viên", bg="#27ae60", fg="white",
                  width=15, command=submit).pack(pady=10)
        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def xem_thongtin_sv_admin(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="THÔNG TIN SINH VIÊN",
                 font=self.title_font, bg="#f0f8ff").pack(pady=10)

        columns = ["Mã SV", "Họ Tên", "Phòng", "Số HĐ chưa TT", "Trạng thái"]
        tree = self.create_scrollable_treeview(
            self.main_frame, columns, [100, 200, 100, 120, 150])

        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT sv.MaSV, sv.HoTen, sv.Phong,
                       (SELECT COUNT(*) FROM HoaDon WHERE MaSV = sv.MaSV AND TrangThai = N'Chưa thanh toán') AS SoHD,
                       CASE WHEN sv.Phong IS NULL THEN N'Chưa có phòng' ELSE ISNULL(p.TrangThai, N'') END
                FROM SinhVien sv LEFT JOIN Phong p ON sv.Phong = p.MaPhong
                ORDER BY sv.MaSV
            """)

            for i, row in enumerate(cursor.fetchall()):
                values = [str(v).strip() if v else "" for v in row]
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                tree.insert("", "end", values=values, tags=(tag,))

            conn.close()

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def xem_thongtin(self):
        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT MaSV, HoTen, Phong, DiaChi, SoDienThoai FROM SinhVien WHERE UserID=?",
                           (self.current_user,))
            sv = cursor.fetchone()

            if sv:
                info = f"--- THÔNG TIN CÁ NHÂN ---\n"
                info += f"Mã SV: {sv[0]}\n"
                info += f"Họ Tên: {sv[1]}\n"
                info += f"Phòng: {sv[2] if sv[2] else 'Chưa có phòng'}\n"
                info += f"Địa Chỉ: {sv[3]}\n"
                info += f"SĐT: {sv[4]}"
                messagebox.showinfo("Thông Tin", info)

            conn.close()

    def xuat_bao_cao_pdf(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Lưu báo cáo PDF"
        )

        if not file_path:
            return

        try:
            c = canvas.Canvas(file_path, pagesize=A4)
            width, height = A4

            c.setFont("Helvetica-Bold", 16)
            c.drawString(100, height - 50, "BAO CAO QUAN LY KY TUC XA")
            c.drawString(
                100, height - 70, f"Ngay: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}")

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                y = height - 100

                cursor.execute("SELECT COUNT(*) FROM SinhVien")
                total_sv = cursor.fetchone()[0]

                cursor.execute(
                    "SELECT COUNT(*) FROM Phong WHERE TrangThai = N'Trống'")
                phong_trong = cursor.fetchone()[0]

                cursor.execute(
                    "SELECT SUM(SoTien) FROM HoaDon WHERE TrangThai = N'Đã thanh toán'")
                doanh_thu = cursor.fetchone()[0] or 0

                c.setFont("Helvetica", 12)
                c.drawString(100, y, f"Tong sinh vien: {total_sv}")
                c.drawString(100, y-20, f"Phong trong: {phong_trong}")
                c.drawString(100, y-40, f"Doanh thu: {doanh_thu:,} VND")

                conn.close()

            c.save()
            messagebox.showinfo("Thành công", f"Đã xuất PDF:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi xuất PDF: {e}")

    def lap_hoadon(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="LẬP HÓA ĐƠN",
                 font=self.title_font, bg="#f0f8ff").pack(pady=20)

        form_frame = tk.Frame(self.main_frame, bg="#f0f8ff")
        form_frame.pack(pady=10)

        fields = ["Mã SV:", "Loại Hóa Đơn:", "Số Tiền:"]
        entries = {}

        for i, field in enumerate(fields):
            tk.Label(form_frame, text=field, bg="#f0f8ff").grid(
                row=i, column=0, padx=10, pady=10, sticky='w')
            entry = tk.Entry(form_frame, width=30)
            entry.grid(row=i, column=1, padx=10, pady=10)
            entries[field.replace(':', '').strip()] = entry

        def submit():
            masv = entries["Mã SV"].get().strip()
            loai = entries["Loại Hóa Đơn"].get().strip()
            sotien = entries["Số Tiền"].get().strip()

            if not all([masv, loai, sotien]):
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ!")
                return

            try:
                sotien = float(sotien)
                if sotien <= 0:
                    raise ValueError
            except:
                messagebox.showerror("Lỗi", "Số tiền phải là số dương!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute(
                        "SELECT MaSV FROM SinhVien WHERE MaSV=?", (masv,))
                    if not cursor.fetchone():
                        messagebox.showerror("Lỗi", "Mã SV không tồn tại!")
                        return

                    cursor.execute("""
                        INSERT INTO HoaDon (MaSV, LoaiHoaDon, SoTien, NgayLap, TrangThai)
                        VALUES (?, ?, ?, GETDATE(), N'Chưa thanh toán')
                    """, (masv, loai, sotien))

                    mahd = cursor.execute("SELECT @@IDENTITY").fetchone()[0]
                    conn.commit()

                    messagebox.showinfo(
                        "Thành công", "Lập hóa đơn thành công!")

                    # Gửi email thông báo
                    self.gui_email_thong_bao(masv, "hoa_don_moi", str(mahd))

                    self.show_welcome()
                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Lỗi", f"Lỗi: {e}")
                finally:
                    conn.close()

        tk.Button(self.main_frame, text="Lập Hóa Đơn", bg="#27ae60", fg="white",
                  width=15, command=submit).pack(pady=10)
        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def tracuu_dangky_tra_phong_sv(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="ĐĂNG KÝ & TRẢ PHÒNG",
                 font=self.title_font, bg="#f0f8ff").pack(pady=10)

        container = tk.Frame(self.main_frame, bg="#f0f8ff")
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # ==== Danh sách phòng trống ====
        list_frame = tk.LabelFrame(container, text="PHÒNG TRỐNG",
                                   font=self.heading_font, bg="#f0f8ff", padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ["Mã Phòng", "Số người", "Sức chứa", "Trạng thái"]

        inner_frame = tk.Frame(list_frame, bg="white")
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        tree = ttk.Treeview(inner_frame, columns=columns,
                            show="headings", height=10)
        widths = [120, 100, 100, 150]
        for i, col in enumerate(columns):
            tree.heading(col, text=col, anchor='center')
            tree.column(col, width=widths[i], anchor='center')

        v_scroll = ttk.Scrollbar(
            inner_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=v_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")

        inner_frame.grid_rowconfigure(0, weight=1)
        inner_frame.grid_columnconfigure(0, weight=1)

        def load_phong_trong():
            for item in tree.get_children():
                tree.delete(item)

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT MaPhong, SoNguoiHienTai, SucChua, TrangThai 
                    FROM Phong 
                    WHERE SoNguoiHienTai < SucChua AND TrangThai = N'Trống' 
                    ORDER BY MaPhong
                """)

                for row in cursor.fetchall():
                    values = [str(v).strip() if v else "" for v in row]
                    tree.insert("", "end", values=values)

                conn.close()

        # ==== Form đăng ký ====
        action_frame = tk.Frame(container, bg="#f0f8ff")
        action_frame.pack(pady=10, fill=tk.X)

        tk.Label(action_frame, text="Mã Phòng:",
                 bg="#f0f8ff").grid(row=0, column=0, padx=5)
        maphong_entry = tk.Entry(action_frame, width=15)
        maphong_entry.grid(row=0, column=1, padx=5)

        def dangky_phong():
            maphong = maphong_entry.get().strip().upper()
            if not maphong:
                messagebox.showerror("Lỗi", "Vui lòng nhập Mã Phòng!")
                return

            conn = connect_db()
            if not conn or not self.current_masv:
                return

            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT Phong FROM SinhVien WHERE MaSV=?", (self.current_masv,))
                current_phong = cursor.fetchone()
                if current_phong and current_phong[0]:
                    messagebox.showerror("Lỗi", "Bạn đã có phòng rồi!")
                    return

                cursor.execute(
                    "SELECT SoNguoiHienTai, SucChua, TrangThai FROM Phong WHERE MaPhong = ?", (maphong,))
                phong = cursor.fetchone()
                if not phong:
                    messagebox.showerror("Lỗi", "Phòng không tồn tại!")
                    return
                if phong[0] >= phong[1]:
                    messagebox.showerror("Lỗi", "Phòng đã đầy!")
                    return

                cursor.execute("UPDATE SinhVien SET Phong = ?, NgayVao = COALESCE(NgayVao, GETDATE()) WHERE MaSV = ?",
                               (maphong, self.current_masv))

                cursor.execute("""
                    UPDATE Phong 
                    SET SoNguoiHienTai = SoNguoiHienTai + 1,
                        TrangThai = CASE WHEN SoNguoiHienTai + 1 >= SucChua THEN N'Đầy' ELSE N'Trống' END
                    WHERE MaPhong = ?
                """, (maphong,))

                conn.commit()
                messagebox.showinfo(
                    "Thành công", f"Đăng ký phòng {maphong} thành công!")
                load_phong_trong()
                maphong_entry.delete(0, tk.END)
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Lỗi", f"Lỗi đăng ký: {e}")
            finally:
                conn.close()

        def tra_phong():
            conn = connect_db()
            if not conn or not self.current_masv:
                return
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT Phong FROM SinhVien WHERE MaSV=?", (self.current_masv,))
                phong = cursor.fetchone()
                if not phong or not phong[0]:
                    messagebox.showerror("Lỗi", "Bạn chưa có phòng để trả!")
                    return

                maphong = phong[0]
                cursor.execute(
                    "UPDATE Phong SET SoNguoiHienTai = SoNguoiHienTai - 1, TrangThai = N'Trống' WHERE MaPhong = ?", (maphong,))
                cursor.execute(
                    "UPDATE SinhVien SET Phong = NULL, NgayVao = NULL WHERE MaSV = ?", (self.current_masv,))

                conn.commit()
                messagebox.showinfo("Thành công", f"Đã trả phòng {maphong}!")
                load_phong_trong()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Lỗi", f"Lỗi trả phòng: {e}")
            finally:
                conn.close()

        # ==== Các nút ====
        btn_frame = tk.Frame(container, bg="#f0f8ff")
        btn_frame.pack(pady=10, fill=tk.X)

        buttons = [
            ("✅ Đăng Ký", "#27ae60", dangky_phong),
            ("❌ Trả Phòng", "#e74c3c", tra_phong),
            ("⬅ Quay Lại", "#95a5a6", self.show_welcome)
        ]

        for text, color, cmd in buttons:
            tk.Button(btn_frame, text=text, bg=color, fg="white",
                      font=("Arial", 11, "bold"), width=14, height=2,
                      command=cmd, relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=8)

        load_phong_trong()

    def lich_su_thanh_toan(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="LỊCH SỬ THANH TOÁN",
                 font=self.title_font, bg="#f0f8ff").pack(pady=10)

        if not self.current_masv:
            messagebox.showerror("Lỗi", "Không tìm thấy thông tin!")
            self.show_welcome()
            return

        columns = ["Mã HĐ", "Loại", "Số tiền",
                   "Ngày lập", "Ngày TT", "Trạng thái"]
        tree = self.create_scrollable_treeview(
            self.main_frame, columns, [80, 150, 120, 120, 120, 120])

        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT MaHoaDon, LoaiHoaDon, SoTien, NgayLap, NgayThanhToan, TrangThai
                FROM HoaDon 
                WHERE MaSV=? 
                ORDER BY NgayLap DESC
            """, (self.current_masv,))

            for i, row in enumerate(cursor.fetchall()):
                values = list(row)
                for j in [3, 4]:
                    if values[j]:
                        values[j] = values[j].strftime("%d/%m/%Y")
                    else:
                        values[j] = ""
                values[2] = f"{values[2]:,} VNĐ"
                values = [str(v).strip() if v else "" for v in values]
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                tree.insert("", "end", values=values, tags=(tag,))
            conn.close()

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def doi_mat_khau(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="ĐỔI MẬT KHẨU",
                 font=self.title_font, bg="#f0f8ff").pack(pady=20)

        form_frame = tk.Frame(self.main_frame, bg="#f0f8ff")
        form_frame.pack(pady=10)

        entries = {}
        fields = [
            ("Mật khẩu hiện tại:", True),
            ("Mật khẩu mới:", True),
            ("Xác nhận mật khẩu mới:", True)
        ]

        for i, (label, is_password) in enumerate(fields):
            tk.Label(form_frame, text=label, bg="#f0f8ff").grid(
                row=i, column=0, padx=10, pady=10, sticky='w')
            entry = tk.Entry(form_frame, width=25,
                             show="•" if is_password else "")
            entry.grid(row=i, column=1, padx=10, pady=10)
            entries[label.replace(':', '')] = entry

        def change_password():
            current_pass = entries["Mật khẩu hiện tại"].get()
            new_pass = entries["Mật khẩu mới"].get()
            confirm_pass = entries["Xác nhận mật khẩu mới"].get()

            if not all([current_pass, new_pass, confirm_pass]):
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ!")
                return

            if new_pass != confirm_pass:
                messagebox.showerror("Lỗi", "Mật khẩu mới không khớp!")
                return

            if len(new_pass) < 6:
                messagebox.showerror(
                    "Lỗi", "Mật khẩu phải có ít nhất 6 ký tự!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("SELECT UserID FROM Users WHERE UserID=? AND Password=?",
                                   (self.current_user, current_pass))
                    if cursor.fetchone():
                        cursor.execute("UPDATE Users SET Password=? WHERE UserID=?",
                                       (new_pass, self.current_user))
                        conn.commit()
                        messagebox.showinfo(
                            "Thành công", "Đổi mật khẩu thành công!")
                        self.show_welcome()
                    else:
                        messagebox.showerror(
                            "Lỗi", "Mật khẩu hiện tại không đúng!")
                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Lỗi", f"Lỗi: {e}")
                finally:
                    conn.close()

        tk.Button(self.main_frame, text="Đổi Mật Khẩu", bg="#27ae60", fg="white",
                  width=15, command=change_password).pack(pady=10)
        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def xem_thoigian_hoadon_thang(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="THỜI GIAN Ở & HÓA ĐƠN THÁNG NÀY",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=15)

        if not self.current_masv:
            messagebox.showerror("Lỗi", "Không tìm thấy thông tin sinh viên!")
            self.show_welcome()
            return

        conn = connect_db()
        if not conn:
            return

        try:
            cursor = conn.cursor()

            # Lấy thông tin cơ bản
            cursor.execute("""
                SELECT HoTen, Phong, NgayVao
                FROM SinhVien 
                WHERE MaSV = ?
            """, (self.current_masv,))
            sv = cursor.fetchone()

            if not sv:
                messagebox.showerror("Lỗi", "Không tìm thấy thông tin!")
                return

            hoten, phong, ngayvao = sv
            today = datetime.date.today()
            songay_o = (today - ngayvao).days if ngayvao else 0

            # Thông tin phòng hiện tại
            info_frame = tk.LabelFrame(self.main_frame, text=" Thông Tin Ở Ký Túc Xá ",
                                       font=self.heading_font, bg="white", padx=20, pady=15)
            info_frame.pack(fill=tk.X, padx=20, pady=10)

            tk.Label(info_frame, text=f"Họ tên: {hoten}", font=("Arial", 12, "bold"),
                     bg="white", fg="#2c3e50").pack(anchor="w", pady=2)
            tk.Label(info_frame, text=f"Phòng hiện tại: {phong if phong else 'Chưa có phòng'}",
                     font=("Arial", 12), bg="white", fg="#e74c3c" if not phong else "#27ae60").pack(anchor="w", pady=2)

            if ngayvao:
                tk.Label(info_frame, text=f"Ngày vào ở: {ngayvao.strftime('%d/%m/%Y')}",
                         font=("Arial", 12), bg="white").pack(anchor="w", pady=2)
                tk.Label(info_frame, text=f"Đã ở: {songay_o} ngày",
                         font=("Arial", 13, "bold"), bg="white", fg="#3498db").pack(anchor="w", pady=5)
            else:
                tk.Label(info_frame, text="Chưa đăng ký phòng nào",
                         font=("Arial", 12, "italic"), bg="white", fg="#95a5a6").pack(pady=10)

            # Hóa đơn tháng hiện tại
            thang_hien_tai = today.strftime("%Y-%m")
            cursor.execute("""
                SELECT LoaiHoaDon, SoTien, TrangThai, NgayLap
                FROM HoaDon 
                WHERE MaSV = ? 
                  AND CONVERT(varchar(7), NgayLap, 126) = ?
                ORDER BY NgayLap DESC
            """, (self.current_masv, thang_hien_tai))

            hoadon_thang = cursor.fetchall()

            hd_frame = tk.LabelFrame(self.main_frame, text=f" Hóa Đơn Tháng {today.strftime('%m/%Y')} ",
                                     font=self.heading_font, bg="white", padx=20, pady=15)
            hd_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            if hoadon_thang:
                tong_tien = 0
                chua_tt = 0

                for hd in hoadon_thang:
                    loai, sotien, trangthai, ngaylap = hd
                    tong_tien += sotien
                    if trangthai == 'Chưa thanh toán':
                        chua_tt += sotien

                    color = "#27ae60" if trangthai == 'Đã thanh toán' else "#e74c3c"
                    status_icon = "paid" if trangthai == 'Đã thanh toán' else "unpaid"

                    row = tk.Frame(hd_frame, bg="white")
                    row.pack(fill=tk.X, pady=3)

                    tk.Label(row, text=f"• {loai}", font=(
                        "Arial", 11), bg="white").pack(side="left")
                    tk.Label(row, text=f"{sotien:,.0f} đ", font=("Arial", 11, "bold"),
                             bg="white", fg="#2c3e50").pack(side="right")
                    tk.Label(row, text=status_icon, font=("Arial", 11),
                             fg=color, bg="white").pack(side="right", padx=20)

                # Tổng kết
                tk.Label(hd_frame, text=f"TỔNG CỘNG THÁNG NÀY: {tong_tien:,.0f} VNĐ",
                         font=("Arial", 14, "bold"), bg="white", fg="#e74c3c").pack(pady=10)
                if chua_tt > 0:
                    tk.Label(hd_frame, text=f"→ Còn phải thanh toán: {chua_tt:,.0f} VNĐ",
                             font=("Arial", 13, "bold"), bg="white", fg="#e67e22").pack()
            else:
                tk.Label(hd_frame, text="Chưa có hóa đơn nào trong tháng này",
                         font=("Arial", 12, "italic"), fg="#95a5a6", bg="white").pack(pady=20)

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi tải dữ liệu: {e}")
        finally:
            conn.close()

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)

    def tao_hoa_don_tu_dong_thang_moi(self):
        """Gọi hàm này mỗi tháng 1 lần (hoặc bấm nút) để tạo hóa đơn tiền phòng cho tất cả SV đang ở"""
        today = datetime.date.today()
        thang_nam = today.strftime("%Y-%m")  # ví: 2025-11

        conn = connect_db()
        if not conn:
            return

        cursor = conn.cursor()
        try:
            # Kiểm tra đã tạo hóa đơn tiền phòng tháng này chưa
            cursor.execute("""
                SELECT COUNT(*) FROM HoaDon 
                WHERE LoaiHoaDon = N'Tiền phòng' 
                  AND CONVERT(varchar(7), NgayLap, 126) = ?
            """, (thang_nam,))
            if cursor.fetchone()[0] > 0:
                print(f"Đã tạo hóa đơn tiền phòng tháng {thang_nam} rồi!")
                return

            # Lấy danh sách SV đang ở phòng
            cursor.execute("""
                SELECT MaSV, HoTen 
                FROM SinhVien 
                WHERE Phong IS NOT NULL AND Phong != ''
            """)
            danh_sach_sv = cursor.fetchall()

            so_luong = len(danh_sach_sv)
            if so_luong == 0:
                print("Không có sinh viên nào đang ở!")
                return

            # ĐỌc tiền phòng từ bảng CauHinh (thay vì hard-code)
            cursor.execute(
                "SELECT GiaTri FROM CauHinh WHERE MaCauHinh = 'TienPhong'")
            result = cursor.fetchone()
            # mặc định 450k nếu chưa có
            tien_phong = int(result[0]) if result else 450000

            # Tạo hóa đơn cho từng người
            for masv, hoten in danh_sach_sv:
                cursor.execute("""
                    INSERT INTO HoaDon (MaSV, LoaiHoaDon, SoTien, NgayLap, TrangThai)
                    VALUES (?, N'Tiền phòng', ?, GETDATE(), N'Chưa thanh toán')
                """, (masv, tien_phong))

                # Gửi email thông báo (giả lập)
                self.gui_email_thong_bao(
                    masv, "hoa_don_moi", f"Tiền phòng tháng {today.strftime('%m/%Y')}")

            conn.commit()
            messagebox.showinfo("Thành công",
                                f"Đã tạo hóa đơn tiền phòng tháng {today.strftime('%m/%Y')}\n"
                                f"Cho {so_luong} sinh viên\n"
                                f"Số tiền: {tien_phong:,} VNĐ/người")
            print(
                f"Tạo xong hóa đơn tiền phòng tháng {thang_nam} cho {so_luong} SV")

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Lỗi", f"Lỗi tạo hóa đơn tự động: {e}")
        finally:
            conn.close()

    def cau_hinh_he_thong(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="⚙️ CẤU HÌNH HỆ THỐNG",
                 font=self.title_font, bg="#f0f8ff", fg="#2c3e50").pack(pady=20)

        conn = connect_db()
        if not conn:
            return
        cursor = conn.cursor()
        cursor.execute(
            "SELECT GiaTri FROM CauHinh WHERE MaCauHinh = 'TienPhong'")
        result = cursor.fetchone()
        current_price = result[0] if result else "450000"
        conn.close()

        form_frame = tk.Frame(self.main_frame, bg="white",
                              relief="raised", bd=3, padx=40, pady=30)
        form_frame.pack(pady=20)

        tk.Label(form_frame, text="Tiền phòng mỗi tháng (VNĐ):",
                 font=("Arial", 14, "bold"), bg="white").pack(anchor="w", pady=(0, 10))
        price_entry = tk.Entry(form_frame, font=(
            "Arial", 18), width=15, justify="center")
        price_entry.pack(pady=10)
        price_entry.insert(0, current_price)

        def luu_cau_hinh():
            try:
                new_price = int(price_entry.get().strip())
                if new_price <= 0:
                    raise ValueError
            except:
                messagebox.showerror("Lỗi", "Vui lòng nhập số nguyên dương!")
                return

            conn = connect_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        IF EXISTS (SELECT * FROM CauHinh WHERE MaCauHinh = 'TienPhong')
                            UPDATE CauHinh SET GiaTri = ? WHERE MaCauHinh = 'TienPhong'
                        ELSE
                            INSERT INTO CauHinh (MaCauHinh, GiaTri, MoTa)
                            VALUES ('TienPhong', ?, N'Tiền phòng mỗi tháng (VNĐ)')
                    """, (str(new_price), str(new_price)))
                    conn.commit()
                    messagebox.showinfo("Thành công",
                                        f"Đã cập nhật tiền phòng thành: {new_price:,} VNĐ/tháng\n"
                                        "Áp dụng từ tháng sau!")
                    self.show_welcome()
                except Exception as e:
                    conn.rollback()
                    messagebox.showerror("Lỗi", f"Lỗi lưu: {e}")
                finally:
                    conn.close()

        tk.Button(form_frame, text="💾 LƯU CẤU HÌNH", bg="#27ae60", fg="white",
                  font=("Arial", 14, "bold"), width=20, height=2, command=luu_cau_hinh).pack(pady=20)

        tk.Button(self.main_frame, text="Quay Lại", bg="#95a5a6", fg="white",
                  font=("Arial", 11, "bold"), width=18, height=2,
                  command=self.show_welcome, relief="flat", cursor="hand2").pack(pady=20)


# Chạy ứng dụng
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()

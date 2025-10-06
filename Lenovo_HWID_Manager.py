import customtkinter as ctk
from tkinter import filedialog, messagebox
import webbrowser
import os

# Inisialisasi tema CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class HWIDManagerModern:
    def __init__(self, master):
        self.master = master
        self.master.title("Lenovo BIOS HWID Manager")
        self.master.geometry("650x450")  # ukuran lebih kecil

        self.bios_file = None
        self.hwid_offset = None
        self.hwid_size = 4096
        self.hwid_data = None

        # --- Sidebar kiri ---
        self.sidebar = ctk.CTkFrame(master, width=150)
        self.sidebar.pack(side="left", fill="y", padx=10, pady=10)

        self.btn_select = ctk.CTkButton(self.sidebar, text="Pilih File BIOS", command=self.select_bios)
        self.btn_preview = ctk.CTkButton(self.sidebar, text="Preview HWID", command=self.preview_hwid)
        self.btn_backup = ctk.CTkButton(self.sidebar, text="Backup HWID", command=self.backup_hwid)
        self.btn_replace = ctk.CTkButton(self.sidebar, text="Replace HWID", command=self.replace_hwid)
        self.btn_restore = ctk.CTkButton(self.sidebar, text="Restore HWID", command=self.restore_hwid)

        self.btn_select.pack(pady=8, fill="x")
        self.btn_preview.pack(pady=8, fill="x")
        self.btn_backup.pack(pady=8, fill="x")
        self.btn_replace.pack(pady=8, fill="x")
        self.btn_restore.pack(pady=8, fill="x")

        # --- Area utama kanan ---
        self.main_area = ctk.CTkFrame(master)
        self.main_area.pack(side="right", expand=True, fill="both", padx=10, pady=10)

        # Label nama file di atas preview
        self.file_name_label = ctk.CTkLabel(
            self.main_area,
            text="Belum ada file BIOS dipilih",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.file_name_label.pack(pady=5)

        # Buat frame untuk text area agar footer tetap terlihat
        self.preview_frame = ctk.CTkFrame(self.main_area)
        self.preview_frame.pack(expand=True, fill="both")

        # Text area scrollable untuk preview HWID atau deskripsi
        self.text_area = ctk.CTkTextbox(self.preview_frame)
        self.text_area.pack(expand=True, fill="both")

        # Footer sebagai link aktif
        self.footer_label = ctk.CTkLabel(
            self.main_area,
            text="Dibuat oleh Inti Computer – www.inticomputer.com",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="cyan"
        )
        self.footer_label.pack(side="bottom", pady=5)
        self.footer_label.bind("<Button-1>", lambda e: webbrowser.open("https://www.inticomputer.com/"))

        # Tampilkan deskripsi tool di awal
        self.show_initial_preview()

    # --- Fungsi ---
    def show_initial_preview(self):
        """Tampilkan deskripsi singkat tool di area preview saat pertama kali dibuka."""
        self.text_area.configure(state="normal")
        self.text_area.delete("1.0", "end")

        description = (
            "Lenovo BIOS HWID Manager adalah tool GUI yang memungkinkan pengguna \n  "
            "untuk melihat, membackup, mengganti, dan merestore HWID atau \n "
            "informasi DMI pada file BIOS Lenovo dengan mudah.\n\n"
            "Menampilkan informasi seperti Serial Number, Product Name, Machine Type, \n"
            "dan UUID dalam format yang mudah dibaca.\n"
        )

        # Sisipkan teks
        self.text_area.insert("1.0", description)
        self.text_area.configure(state="disabled")  # user tidak bisa mengubah teks

    def select_bios(self):
        self.bios_file = filedialog.askopenfilename(title="Pilih File BIOS", filetypes=[("BIOS Files", "*.bin *.rom")])
        if self.bios_file:
            self.file_name_label.configure(text=os.path.basename(self.bios_file))
            self.hwid_offset = None
            self.hwid_data = None
            self.text_area.configure(state="normal")
            self.text_area.delete("1.0", "end")
            self.text_area.configure(state="disabled")

    def find_hwid_offset(self):
        with open(self.bios_file, "rb") as f:
            data = f.read()
        offset = data.find(b"LENV")
        if offset == -1:
            raise ValueError("Blok HWID (LENV) tidak ditemukan!")
        return offset

    def parse_hwid(self, data):
        """Parsing field HWID menjadi dictionary. Sesuaikan offset & panjang field sesuai BIOS."""
        try:
            sn = data[0:12].decode('ascii', errors='ignore').strip()
            product_name = data[12:32].decode('ascii', errors='ignore').strip()
            machine_type = data[32:40].decode('ascii', errors='ignore').strip()
            uuid = data[40:56].hex().upper()
            return {
                "Serial Number": sn,
                "Product Name": product_name,
                "Machine Type": machine_type,
                "UUID": uuid
            }
        except Exception as e:
            return {"Error": str(e)}

    def preview_hwid(self):
        if not self.bios_file:
            messagebox.showwarning("Peringatan", "Pilih file BIOS dulu!")
            return
        try:
            self.hwid_offset = self.find_hwid_offset()
            with open(self.bios_file, "rb") as f:
                f.seek(self.hwid_offset)
                self.hwid_data = f.read(self.hwid_size)

            parsed = self.parse_hwid(self.hwid_data)
            display_text = ""
            for key, value in parsed.items():
                display_text += f"{key}: {value}\n"

            self.text_area.configure(state="normal")
            self.text_area.delete("1.0", "end")
            self.text_area.insert("end", display_text)
            self.text_area.configure(state="disabled")
            messagebox.showinfo("Info", f"HWID ditemukan di offset 0x{self.hwid_offset:X}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def backup_hwid(self):
        if not self.hwid_data:
            messagebox.showwarning("Peringatan", "Preview HWID dulu sebelum backup!")
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".bin", title="Simpan Backup HWID", initialfile="hwid_backup.bin")
        if save_path:
            with open(save_path, "wb") as f:
                f.write(self.hwid_data)
            messagebox.showinfo("Sukses", f"HWID berhasil dibackup ke {save_path}")

    def replace_hwid(self):
        if not self.bios_file:
            messagebox.showwarning("Peringatan", "Pilih file BIOS dulu!")
            return
        hwid_file = filedialog.askopenfilename(title="Pilih File HWID untuk Replace", filetypes=[("BIN Files", "*.bin")])
        if not hwid_file:
            return
        with open(hwid_file, "rb") as f:
            new_hwid = f.read()
        if len(new_hwid) != self.hwid_size:
            messagebox.showwarning("Peringatan", f"Ukuran HWID baru ({len(new_hwid)}) berbeda dari HWID asli ({self.hwid_size})")
            return
        bios_data = bytearray(open(self.bios_file, "rb").read())
        bios_data[self.hwid_offset:self.hwid_offset+len(new_hwid)] = new_hwid

        # Tambahkan "-modified" pada nama file asli sebagai default
        base_name = os.path.basename(self.bios_file)
        name, ext = os.path.splitext(base_name)
        default_name = f"{name}-modified{ext}"

        save_path = filedialog.asksaveasfilename(defaultextension=ext, title="Simpan BIOS Baru", initialfile=default_name)
        if save_path:
            with open(save_path, "wb") as f:
                f.write(bios_data)
            messagebox.showinfo("Sukses", f"BIOS baru berhasil dibuat: {save_path}")

    def restore_hwid(self):
        if not self.bios_file:
            messagebox.showwarning("Peringatan", "Pilih file BIOS dulu!")
            return
        backup_file = filedialog.askopenfilename(title="Pilih Backup HWID untuk Restore", filetypes=[("BIN Files", "*.bin")])
        if not backup_file:
            return
        with open(backup_file, "rb") as f:
            restore_hwid = f.read()
        if len(restore_hwid) != self.hwid_size:
            messagebox.showwarning("Peringatan", f"Ukuran backup HWID ({len(restore_hwid)}) berbeda dari HWID asli ({self.hwid_size})")
            return
        bios_data = bytearray(open(self.bios_file, "rb").read())
        bios_data[self.hwid_offset:self.hwid_offset+len(restore_hwid)] = restore_hwid
        save_path = filedialog.asksaveasfilename(defaultextension=".bin", title="Simpan BIOS Restore", initialfile="bios_restored.bin")
        if save_path:
            with open(save_path, "wb") as f:
                f.write(bios_data)
            messagebox.showinfo("Sukses", f"BIOS berhasil direstore: {save_path}")

# --- Jalankan GUI ---
if __name__ == "__main__":
    root = ctk.CTk()
    app = HWIDManagerModern(root)
    root.mainloop()

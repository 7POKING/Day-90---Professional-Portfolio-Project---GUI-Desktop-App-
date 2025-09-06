#使用tkinter 做GUI
import tkinter as tk
from tkinter import messagebox
import time
import os
import sys
import datetime

if hasattr(sys, '_MEIPASS'):
    os.environ['TCL_LIBRARY'] = os.path.join(sys.MEIPASS, 'tcl', 'tcl8.6')
    os.environ['TK_LIBRARY'] = os.path.join(sys._MEIPASS, 'tcl', 'tk8.6')

class DangerousWriterApp:
    count = 0
    
    
    #讀取次數計算
    @classmethod
    def load_count(cls):
        if os.path.exists("run_count.txt"):
            with open("run_count.txt", "r") as f:
                cls.count = int(f.read())
        else:
            cls.count=0
    
    @classmethod
    def save_count(cls):
        with open("run_count.txt", "w") as f:
            f.write(str(cls.count))
        
        # DangerousWriterApp.count +=1
        # print(DangerousWriterApp.count)
    
    
    def __init__(self, root):
        self.root = root
        self.root.title("The Most Dangerous Writing App")
        
        #顯示讀取次數
        DangerousWriterApp.count +=1
        DangerousWriterApp.save_count()
        print(f"run {DangerousWriterApp.count} times")
                
    
        
        
        #===================設定變數====================    
        self.inactive_limit = 10 #預設秒數
        self.backup_text = ""
        self.last_keypress_time = time.time()
        self.reminding_time = self.inactive_limit
        self.countdown_started = False  # 標誌，指示倒數計時是否已啟動
        self.after_id = None #用來記錄after的ID # 用於儲存 tk.after() 的 ID，以便取消
        
        # ===================GUI佈局====================
        self.top_frame = tk.Frame(root)
        self.top_frame.pack(pady=5)
        
        # 顯示目前時間限制的標籤
        self.display_time = tk.Label(self.top_frame, text = f"Current Setting:{self.inactive_limit} sec.")
        self.display_time.pack(side=tk.LEFT)
        
        #修改為跳出視窗輸入-------------------------------------------------------------
        #這個Entry 僅用於顯示當前設定的時間限制，不可直接輸入
        # self.display_time_entry = tk.Label(self.top_frame, text=self.inactive_limit )
        # self.display_time_entry.pack(side=tk.LEFT)
        
        #出現彈跳視窗
        self.set_time_button = tk.Button(self.top_frame, text="Set New time", command= self._open_set_time_dialog)
        self.set_time_button.pack(side=tk.LEFT, padx=5)
        
        
        # 恢復文字按鈕
        self.restore_button = tk.Button(self.top_frame, text= "Restore text", command=self.restore_text)
        self.restore_button.pack(side=tk.LEFT, padx =5)
        
        # 倒數計時顯示標籤
        self.countdown_label = tk.Label(root, text= f"{self.inactive_limit} sec", font=("Helvetica", 24), fg="red")
        self.countdown_label.pack()
        
        # 文字輸入區域
        self.text_widget = tk.Text(root,wrap="word", font=("Helvetica", 14))
        self.text_widget.pack(expand=True, fill="both", padx=10, pady=10)
        
        #綁定鍵盤事件
        self.text_widget.bind("<Key>", self.on_key_press)
        
         # 啟動不活動檢查 (會根據 countdown_started 決定是否實際倒數)
        self.check_inactivity()
        
      
    def _open_set_time_dialog(self):
        """
        開啟一個Toplevel 視窗，讓使用者輸入新的不活動時間限制。
        """
        #在開啟對話框之前，先暫停目前的倒數計時，避免重複執行
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
            self.countdown_started =False #重設倒數狀態為未啟動
        
        #創建一個新的頂層視窗
        dialog_window = tk.Toplevel(self.root)
        dialog_window.title("Set Inactivity Time")
        dialog_window.geometry("300x150")
        dialog_window.resizable(False, False)#防止使用者調整大小
        
        #使對話框變成模態(model)，強迫使用者先與其互動
        dialog_window.grab_set()
        
        #提示標籤
        tk.Label(dialog_window, text="Enter new inactivity limit (seconds):").pack(pady=10)
        
        #用於輸入新時間的Entry
        new_time_entry = tk.Entry(dialog_window, width =10)
        new_time_entry.insert(0, str(self.inactive_limit))
        new_time_entry.pack(pady=5)
        new_time_entry.focus_set() #將焦點設置到輸入框

        
        
        def on_ok_dialog():
            """
            處理對話框中[OK]按鈕的點擊事件
            """
            try:
                seconds = int(new_time_entry.get())
                if seconds<=0:
                    raise ValueError("time have great then 0")
                
                #更新主應用程式的變數
                self.inactive_limit = seconds
                self.reminding_time = seconds
                self.last_keypress_time = time.time() #重設最後按鍵時間
                
                #更新主視窗上顯示的時間限制
                # self.display_time_entry.config(text=str(self.inactive_limit))
                
                self.display_time.config(text=f"Current Setting: {self.inactive_limit} sec.")
                
                messagebox.askokcancel("set successful", f"new limit set in {seconds} sec.")

                
                #修正跳秒數的問題                
                if self.after_id:
                    self.root.after_cancel(self.after_id)
                    self.after_id= None
                self.countdown_started= True
                self.countdown_label.config(text=f"Time Remaining: {self.inactive_limit} sec.")
                self.last_keypress_time = time.time()+1
                self.after_id = self.root.after(1000, self.check_inactivity)
                print(self.after_id)
                    
                dialog_window.destroy()
                dialog_window.grab_release() #釋放模擬態
                
                
            except ValueError as e:
                messagebox.showerror(f"error: no value{e}")
                new_time_entry.focus_set()
                    
        def on_cancel_dialog():
                """
                處理對話框中[Cancel]按鈕的點擊事件。
                """
                messagebox.showinfo("Cancelled","The time setting has been canceled.")
                #如果在開啟對話框前倒數計時是暫停的，則這裡不需要特別處理。
                #如果是從已暫停的狀態進入，那麼離開時也保持暫停
                if not self.countdown_started:
                    self.countdown_started = True
                    self.check_inactivity()
                    self.countdown_started = False
                    
                dialog_window.destroy()
                dialog_window.grab_release() #釋放模擬態

            # 對話框中的按鈕
        ok_button = tk.Button(dialog_window, text="OK", command=on_ok_dialog)
        ok_button.pack(side=tk.LEFT, padx=20, pady=10)

        cancel_button = tk.Button(dialog_window, text="Cancel", command=on_cancel_dialog)
        cancel_button.pack(side=tk.RIGHT, padx=20, pady=10)                
      
        
        #讓主視窗等待這個關閉
        self.root.wait_window(dialog_window)
        
           
            
    def on_key_press(self, event):
        """
        每次鍵盤按鍵時觸發，重設最後按鍵時間和剩餘時間，
        如果倒數計時未開始，則啟動這個methond
        """
        self.last_keypress_time = time.time()
        self.reminding_time = self.inactive_limit
        
         # 如果倒數計時尚未啟動 (例如應用程式剛開啟或時間到後)
        # 則設定為已啟動並強制檢查一次，確保倒數從此開始
        if not self.countdown_started:
            self.countdown_started = True
            #強制立即檢查一次，而不是等待下一個1秒
            self.check_inactivity()
    
    def check_inactivity(self):
        current_time = time.time()
        elasped = current_time - self.last_keypress_time
        self.reminding_time = max(0, int(self.inactive_limit-elasped))
        self.countdown_label.config(text=f"Time Remaining: {self.reminding_time} sec.")
        
        # if elasped > self.inactive_limit:
        if self.reminding_time <=0:
            # 備份所有文字
            self.backup_text = self.text_widget.get("1.0", tk.END)
            # 清除所有文字
            self.text_widget.delete("1.0", tk.END)
            messagebox.showwarning("Time's UP", "over time")
            
            
            if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id = None
                self.countdown_started =False #重設倒數狀態為未啟動
                
            self.last_keypress_time =time.time()    
            self.reminding_time = self.inactive_limit
            
        else: 
        # 紀錄after 回傳ID
            self.after_id = self.root.after(1000, self.check_inactivity)
  

    def restore_text(self):
        print(self.backup_text.strip())
        #在按下時暫停計時
        
        if self.backup_text.strip():
            current_text = self.backup_text.strip()
          
            self.text_widget.insert("1.0", current_text)
            export_confirm = messagebox.askokcancel("Keep restore", "Do you need explort text")
            print(export_confirm)
            if export_confirm:
                print(f"this is self.after_id: {self.after_id}")
                # if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id= None
                self.countdown_started=False
                try:
                    # timestamp = datetime.datetime.now()
                    filename = f'{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}_dangerous_writer_export.txt'
                    with open(f"{filename}_dangerous_writer_export.txt", "w", encoding="utf-8") as f:
                        f.write(current_text)
                        messagebox.showinfo("Export success" , f"file name is {filename}")
                except Exception as e:
                    messagebox.showerror("Error", f"Export failure: {e}")
            
            else:
                messagebox.showinfo("Cancel restore", "Restart after pressing OK")
                self.text_widget.delete("1.0", tk.END)
                self.backup_text = ""
                if messagebox.askokcancel:
                    
                    if self.after_id:
                        self.root.after_cancel(self.after_id)
                        self.after_id= None
                    self.countdown_started= True
                    self.countdown_label.config(text=f"Time Remaining: {self.inactive_limit} sec.")
                    self.last_keypress_time = time.time()+1
                    self.after_id = self.root.after(1000, self.check_inactivity)
                    

                 
        else:
            messagebox.showinfo("Export Tip","Current text area is empty, no need to export \n Restart after pressing OK" )
            if messagebox.askokcancel:
                self.last_keypress_time = time.time()
                self.reminding_time = self.inactive_limit
                self.countdown_started =True
                self.check_inactivity()
    # 增加restore_text()，按下確定前才繼續計時，與新增匯出txt檔功能



if __name__ =="__main__":
    DangerousWriterApp.load_count()
    root = tk.Tk()
    app = DangerousWriterApp(root)
    root.mainloop()
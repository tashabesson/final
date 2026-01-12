import tkinter as tk
from gui import FinancialPlannerGUI

def main():
    root = tk.Tk()
    app = FinancialPlannerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
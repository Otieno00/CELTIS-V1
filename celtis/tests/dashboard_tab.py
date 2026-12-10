import ast
import tkinter as tk
from tkinter import ttk
from datetime import datetime

import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ..ui.base_tab import BaseTab


CATEGORY_LABEL = {
    "compaction":    "Compaction",
    "psd":           "PSD",
    "cbr":           "CBR",
    "atterberg":     "Atterberg",
    "field_density": "Field Density",
    "stabilization": "Stabilization",
    "agg_moisture":  "Aggregate",
    "agg_rd":        "Aggregate",
    "agg_fi":        "Aggregate",
    "agg_ei":        "Aggregate",
    "agg_acv":       "Aggregate",
    "agg_tfv":       "Aggregate",
    "agg_aiv":       "Aggregate",
    "agg_laa":       "Aggregate",
    "fine_aggregate":"Aggregate",
    "agg_report":    "Aggregate",
}


class DashboardTab(BaseTab):
    tab_label = "📊 Dashboard"
    _last_visible = False
    _poll_id      = None
    _event_bound  = False
    _fig          = None
    _canvas       = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


    def _ensure_app_logs(self):
        try:
            self.db.execute(
                """CREATE TABLE IF NOT EXISTS app_logs (
                       id       INTEGER PRIMARY KEY AUTOINCREMENT,
                       category TEXT NOT NULL,
                       data     TEXT NOT NULL
                   )"""
            )
            self.db.commit()
        except Exception as e:
            print(f"[ERROR] could not create app_logs: {e}")

    def build(self):
        self._ensure_app_logs()

        for widget in self.winfo_children():
            widget.destroy()
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=8, pady=4)
        ttk.Button(
            btn_frame,
            text="🔄 Refresh Data",
            command=self.refresh,
        ).pack(side=tk.LEFT)

        stats = self._stats()
        sf = ttk.LabelFrame(self, text="Laboratory Statistics", padding=10)
        sf.pack(fill=tk.X, pady=8, padx=8)

        for ci, (k, v) in enumerate(stats.items()):
            card = tk.Frame(sf, relief=tk.RAISED, bd=2, bg="white",
                            padx=10, pady=8)
            card.grid(row=0, column=ci, padx=8, pady=4)
            tk.Label(card, text=k, bg="white",
                     font=("Times New Roman", 12)).pack()
            tk.Label(card, text=str(v), bg="white",
                     font=("Times New Roman", 12, "bold"),
                     fg="#2c3e50").pack()

        cf = ttk.Frame(self)
        cf.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5), dpi=90)
        self.fig.patch.set_facecolor("#f8f8f8")

        counts = {k: v for k, v in self._counts().items() if v > 0}
        palette = ["#3498db", "#2ecc71", "#e74c3c", "#f39c12",
                   "#9b59b6", "#1abc9c", "#e67e22", "#34495e",
                   "#95a5a6", "#c0392b"]
        if counts:
            ax1.pie(list(counts.values()),
                    labels=list(counts.keys()),
                    autopct="%1.0f%%",
                    colors=palette[:len(counts)])
        else:
            ax1.text(0.5, 0.5, "No test data yet",
                     ha="center", va="center",
                     transform=ax1.transAxes, fontsize=12, color="gray")
        ax1.set_title("Test Distribution by Category", fontweight="bold")

        monthly = self._monthly()
        ax2.bar(list(monthly.keys()), list(monthly.values()),
                color="#3498db", edgecolor="white", linewidth=0.5)
        ax2.set_title("Monthly Test Count", fontweight="bold")
        ax2.set_xlabel("Month")
        ax2.set_ylabel("Count")
        ax2.set_ylim(0, max(5, max(monthly.values()) + 1))
        plt.tight_layout()

        self.canvas = FigureCanvasTkAgg(self.fig, cf)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        if not self._event_bound:
            try:
                top = self.winfo_toplevel()
                top.bind("<<TestSaved>>", self._on_test_saved, add="+")
                self._event_bound = True
            except Exception as e:
                print(f"[dashboard] could not bind <<TestSaved>>: {e}")

        if self._poll_id is None:
            self._watch_visibility()

    def destroy(self):
        if self._poll_id is not None:
            try:
                self.after_cancel(self._poll_id)
            except Exception:
                pass
            self._poll_id = None

        if self._event_bound:
            try:
                self.winfo_toplevel().unbind("<<TestSaved>>")
            except Exception:
                pass
            self._event_bound = False

        if getattr(self, "fig", None) is not None:
            try:
                plt.close(self.fig)
            except Exception:
                pass
            self.fig = None

        super().destroy()

    def refresh(self):
        if getattr(self, "canvas", None) is not None:
            try:
                self.canvas.get_tk_widget().destroy()
            except Exception:
                pass
            self.canvas = None

        if getattr(self, "fig", None) is not None:
            try:
                plt.close(self.fig)
            except Exception:
                pass
            self.fig = None

        for widget in self.winfo_children():
            widget.destroy()

        self.build()

    def _on_test_saved(self, _event=None):
        try:
            if self.winfo_exists() and self.winfo_viewable():
                self.refresh()
        except Exception:
            pass

    def _watch_visibility(self):
        if not self.winfo_exists():
            self._poll_id = None
            return

        visible = self.winfo_viewable()
        if visible and not self._last_visible:
            self._last_visible = True
            self.refresh()
            return

        self._last_visible = visible
        self._poll_id = self.after(800, self._watch_visibility)

    def _extract_date(self, val):
        if isinstance(val, (tuple, list)) and val:
            try:
                return datetime.strptime(
                    str(val[0])[:10], "%Y-%m-%d").strftime("%Y-%m-%d")
            except (ValueError, TypeError):
                return None
        if isinstance(val, dict):
            for key in ("date", "datetime", "timestamp"):
                if key in val:
                    try:
                        return datetime.strptime(
                            str(val[key])[:10], "%Y-%m-%d").strftime("%Y-%m-%d")
                    except (ValueError, TypeError):
                        return None
        return None

    def _iter_app_logs(self):
        try:
            rows = self.db.execute(
                "SELECT category, data FROM app_logs").fetchall()
        except Exception as e:
            print(f"[ERROR] app_logs: {e}")
            return

        for cat, raw in rows:
            val = raw
            if isinstance(raw, str):
                try:
                    val = ast.literal_eval(raw)
                except (ValueError, SyntaxError):
                    val = raw
            yield cat, val, self._extract_date(val)

    def _counts(self):
        d = {"Concrete": 0, "Soil": 0, "Asphalt": 0, "Aggregate": 0,
             "Compaction": 0, "PSD": 0, "CBR": 0,
             "Atterberg": 0, "Field Density": 0, "Stabilization": 0}

        for table, label in [("concrete_tests",  "Concrete"),
                             ("soil_tests",      "Soil"),
                             ("asphalt_tests",   "Asphalt"),
                             ("aggregate_tests", "Aggregate")]:
            try:
                d[label] += self.db.execute(
                    f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            except Exception as e:
                print(f"[ERROR] counts {table}: {e}")

        for cat, _, _ in self._iter_app_logs():
            label = CATEGORY_LABEL.get(cat, cat.title())
            d[label] = d.get(label, 0) + 1

        return d

    def _stats(self):
        d = {k: v for k, v in self._counts().items() if v > 0}
        d["Total"] = sum(d.values())

        try:
            a = self.db.execute(
                "SELECT AVG(compressive_strength) FROM concrete_tests"
            ).fetchone()[0]
            d["Avg Concrete Str."] = f"{a:.1f} MPa" if a else "N/A"
        except Exception:
            d["Avg Concrete Str."] = "N/A"

        return d

    def _monthly(self):
        yr = datetime.now().year
        months = {datetime(yr, m, 1).strftime("%b"): 0 for m in range(1, 13)}

        for table in ["concrete_tests", "soil_tests",
                      "asphalt_tests", "aggregate_tests"]:
            try:
                for (m,) in self.db.execute(
                    f"SELECT strftime('%m', date) FROM {table} "
                    f"WHERE strftime('%Y', date)=?", (str(yr),)
                ).fetchall():
                    months[datetime(yr, int(m), 1).strftime("%b")] += 1
            except Exception as e:
                print(f"[ERROR] monthly {table}: {e}")

        for _, _, ds in self._iter_app_logs():
            if ds and ds.startswith(str(yr)):
                m = int(ds[5:7])
                months[datetime(yr, m, 1).strftime("%b")] += 1

        return months
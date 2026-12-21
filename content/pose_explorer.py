"""
Vehicle pose explorer (SE(2)) for Jupyter / JupyterLite.

    %matplotlib ipympl
    from pose_explorer import PoseExplorer
    explorer = PoseExplorer()
    explorer

Drag the vehicle or its yellow heading handle, or use the sliders.
From Python: explorer.pose, explorer.T (3x3 transform), explorer.set(x=..., y=..., theta=..., kind=...)
"""
import math

import ipywidgets as widgets
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from IPython.display import clear_output, display
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as MPath
from matplotlib.transforms import Affine2D

__all__ = ["PoseExplorer"]

S = 50.0                     # shape-drawing pixels per grid unit
START = {"x": 1.0, "y": 1.0, "theta": 30.0, "kind": "car"}
LIM = {"x": 5.0, "y": 5.0, "theta": 180.0}
NAMES = {"x": "x position", "y": "y position", "theta": "theta, heading (deg)"}
KINDS = {"car": "Car", "robot": "Wheeled robot", "plane": "Aircraft", "quad": "Quadcopter"}

FLOOR = "#0f5257"
HOT = "#ff6a3d"
DARK = "#122a2c"
GLASS = "#17383b"
DEEP = "#d94d23"
CREAM = "#fff3c4"
YELLOW = "#ffd166"
X_COL = "#ff9c7c"
Y_COL = "#9fe3d6"

BODY_R = 48 / S              # grab radius of the vehicle body (units)
KNOB_X = 82 / S              # heading handle distance from vehicle origin
KNOB_R = 24 / S              # grab radius of the heading handle
LW = 0.8                     # SVG stroke px -> matplotlib points


def clamp(v, m):
    return max(-m, min(m, v))


def round2(v):
    r = round(v * 100) / 100
    return 0.0 if r == 0 else r


def fix(v):
    return f"{0.0 if abs(v) < 5e-4 else v:.3f}"


M, L, Q, Z = MPath.MOVETO, MPath.LINETO, MPath.CURVE3, MPath.CLOSEPOLY


def path(*segs):
    """Build a Path from (code, points...) tuples; Q takes control + end."""
    verts, codes = [], []
    for code, *pts in segs:
        if code == Q:
            verts += pts
            codes += [Q, Q]
        elif code == Z:
            verts.append((0, 0))
            codes.append(Z)
        else:
            verts.append(pts[0])
            codes.append(code)
    return MPath(verts, codes)


def rrect(x, y, w, h, r, color):
    return FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                          fc=color, ec="none")


def fill(p, color, **kw):
    return PathPatch(p, fc=color, ec="none", **kw)


def stroke(p, color, width):
    return PathPatch(p, fc="none", ec=color, lw=width * LW, capstyle="round")


def seg(x1, y1, x2, y2, color, width):
    return stroke(path((M, (x1, y1)), (L, (x2, y2))), color, width)


def shape_car():
    return [
        rrect(-30, -26, 16, 52, 3, DARK), rrect(14, -26, 16, 52, 3, DARK),
        rrect(-44, -22, 88, 44, 12, HOT),
        fill(path((M, (8, -17)), (Q, (20, 0), (8, 17)), (L, (-2, 14)), (L, (-2, -14)), (Z,)), GLASS),
        Polygon([(-30, -14), (-22, -14), (-22, 14), (-30, 14)], fc=GLASS, ec="none"),
        seg(40, -17, 40, -9, CREAM, 5), seg(40, 9, 40, 17, CREAM, 5),
    ]


def shape_robot():
    return [
        rrect(-15, -44, 30, 12, 4, DARK), rrect(-15, 32, 30, 12, 4, DARK),
        Circle((0, 0), 36, fc=HOT, ec="none"), Circle((0, 0), 24, fc=DEEP, ec="none"),
        stroke(path((M, (28, -12)), (Q, (34, 0), (28, 12))), CREAM, 6),
    ]


def shape_plane():
    return [
        Polygon([(10, -6), (-14, -46), (-24, -46), (-12, -6)], fc=DEEP, ec="none"),
        Polygon([(10, 6), (-14, 46), (-24, 46), (-12, 6)], fc=DEEP, ec="none"),
        Polygon([(-34, -4), (-46, -18), (-52, -18), (-46, 0), (-52, 18), (-46, 18), (-34, 4)],
                fc=DEEP, ec="none"),
        fill(path((M, (48, 0)), (Q, (40, -8), (26, -8)), (L, (-40, -8)), (Q, (-50, 0), (-40, 8)),
                  (L, (26, 8)), (Q, (40, 8), (48, 0)), (Z,)), HOT),
        fill(path((M, (34, -5)), (Q, (40, 0), (34, 5)), (L, (29, 4)), (L, (29, -4)), (Z,)), GLASS),
    ]


def shape_quad():
    arts = [seg(-28, -28, 28, 28, DARK, 8), seg(-28, 28, 28, -28, DARK, 8)]
    # Front rotors are light, rear rotors orange, so the heading is readable.
    for x, y, c in [(28, -28, CREAM), (28, 28, CREAM), (-28, -28, HOT), (-28, 28, HOT)]:
        arts += [
            Circle((x, y), 19, fc=c, alpha=0.3, ec="none"),
            Circle((x, y), 19, fc="none", ec=c, lw=2.5 * LW),
            seg(x - 15, y - 6, x + 15, y + 6, c, 4),
            Circle((x, y), 4, fc=DARK, ec="none"),
        ]
    arts += [rrect(-19, -13, 38, 26, 9, HOT), Circle((14, 0), 5, fc=GLASS, ec="none")]
    return arts


SHAPES = {"car": shape_car, "robot": shape_robot, "plane": shape_plane, "quad": shape_quad}


class PoseExplorer:
    """Interactive SE(2) pose explorer: ipywidgets controls + an ipympl figure.

    Use from Python too:
        explorer.pose            -> dict with x, y, theta (deg), kind
        explorer.T               -> 3x3 numpy homogeneous transform (vehicle -> observer)
        explorer.set(x=2, theta=45)
    """

    def __init__(self, x=START["x"], y=START["y"], theta=START["theta"], kind=START["kind"]):
        self.pose = {"x": float(x), "y": float(y), "theta": float(theta), "kind": kind}
        self.syncing = False
        self.dragging = None
        self.grab_offset = (0.0, 0.0)
        self.current_kind = None
        self.interactive = "ipympl" in matplotlib.get_backend().lower() or "widget" in matplotlib.get_backend().lower()

        with plt.ioff():
            self.fig = plt.figure(figsize=(6.2, 6.2))
        self.ax = self.fig.add_axes([0.01, 0.01, 0.98, 0.98])
        self._build_scene()
        self._build_controls()

        if self.interactive:
            c = self.fig.canvas
            c.header_visible = False
            c.footer_visible = False
            c.toolbar_visible = False
            c.resizable = False
            c.capture_scroll = False
            c.mpl_connect("button_press_event", self._on_press)
            c.mpl_connect("motion_notify_event", self._on_move)
            c.mpl_connect("button_release_event", self._on_release)
            view = c
            hint = "Drag the vehicle, or its yellow heading handle, or use the controls."
        else:
            view = widgets.Output()
            hint = ("Static plot mode (ipympl not active): use the controls. "
                    "Run the setup cell and restart the kernel to enable dragging.")
        self.view = view
        self.hint.value = f"<span style='color:#4b6365'>{hint}</span>"
        self.widget = widgets.HBox(
            [view, self.panel],
            layout=widgets.Layout(align_items="center", flex_flow="row wrap", gap="16px"),
        )
        self.draw()

    def _ipython_display_(self):
        display(self.widget)

    # ---- math --------------------------------------------------------------
    @property
    def T(self):
        r = math.radians(self.pose["theta"])
        c, s = math.cos(r), math.sin(r)
        return np.array([[c, -s, self.pose["x"]], [s, c, self.pose["y"]], [0.0, 0.0, 1.0]])

    # ---- scene -------------------------------------------------------------
    def _build_scene(self):
        ax = self.ax
        ax.set_facecolor(FLOOR)
        self.fig.patch.set_facecolor(FLOOR)
        ax.set_xlim(-6, 6)
        ax.set_ylim(-6, 6)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)

        txt = dict(color="white", fontsize=10)
        for i in range(-5, 6):
            kw = dict(color="white", alpha=0.7, lw=2) if i == 0 else dict(color="white", alpha=0.14, lw=1)
            ax.plot([i, i], [-5, 5], **kw)
            ax.plot([-5, 5], [i, i], **kw)
        ax.add_patch(Polygon([(5.24, 0), (4.96, 0.14), (4.96, -0.14)], fc="white"))
        ax.add_patch(Polygon([(0, 5.24), (-0.14, 4.96), (0.14, 4.96)], fc="white"))
        ax.text(5.4, 0, "x", va="center", **txt)
        ax.text(0, 5.45, "y", ha="center", **txt)
        ax.text(5, -0.38, "5", ha="center", **txt)
        ax.text(-5, -0.38, "-5", ha="center", **txt)
        ax.text(-0.24, 5, "5", ha="right", va="center", **txt)
        ax.text(-0.24, -5, "-5", ha="right", va="center", **txt)

        (self.pos_line,) = ax.plot([], [], color="white", lw=3 * LW, ls=(0, (3, 2.2)))
        ax.plot([0, 1], [0, 0], color=X_COL, lw=5 * LW, solid_capstyle="round")
        ax.plot([0, 0], [0, 1], color=Y_COL, lw=5 * LW, solid_capstyle="round")
        ax.add_patch(Circle((0, 0), 7 / S, fc="white", zorder=3))
        ax.text(-0.2, -0.42, "observer", ha="right", **txt)
        (self.ref_line,) = ax.plot([], [], color="white", alpha=0.6, lw=2 * LW, ls=(0, (1.2, 2)))
        (self.arc,) = ax.plot([], [], color=YELLOW, lw=4 * LW)

        # One mutable affine maps the SVG-style vehicle frame into the observer frame.
        self.vtf = Affine2D()
        self.vtrans = self.vtf + ax.transData
        self.shape_artists = []
        for a in [seg(0, 0, 74, 0, X_COL, 4), seg(0, 0, 0, -44, Y_COL, 4),
                  Circle((82, 0), 10, fc=YELLOW, ec=DARK, lw=2 * LW)]:
            a.set_transform(self.vtrans)
            a.set_zorder(6)
            ax.add_artist(a)
        self.tag = ax.text(0, 0, "", ha="center", va="center", **txt)

    def _set_shape(self, kind):
        for a in self.shape_artists:
            a.remove()
        self.shape_artists = SHAPES[kind]()
        for a in self.shape_artists:
            a.set_transform(self.vtrans)
            a.set_zorder(5)
            self.ax.add_artist(a)
        self.current_kind = kind

    # ---- controls ----------------------------------------------------------
    def _build_controls(self):
        style = {"description_width": "initial"}
        wide = widgets.Layout(width="340px")
        self.sliders = {}
        for k in LIM:
            s = widgets.FloatSlider(
                value=self.pose[k], min=-LIM[k], max=LIM[k],
                step=1.0 if k == "theta" else 0.05,
                readout_format=".0f" if k == "theta" else ".2f",
                description=NAMES[k], style=style, layout=wide, continuous_update=True,
            )
            s.observe(lambda ch, k=k: self._on_slider(k, ch["new"]), names="value")
            self.sliders[k] = s
        self.kind = widgets.Dropdown(options=[(v, k) for k, v in KINDS.items()],
                                     value=self.pose["kind"], description="Vehicle", style=style)
        self.kind.observe(lambda ch: None if self.syncing else self.set(kind=ch["new"]), names="value")
        self.reset = widgets.Button(description="Reset pose")
        self.reset.on_click(lambda b: self.set(x=0.0, y=0.0, theta=0.0))
        self.matrix = widgets.HTML()
        self.hint = widgets.HTML()
        self.panel = widgets.VBox([
            widgets.HTML("<h3 style='margin:0'>Vehicle pose explorer</h3>"),
            self.hint,
            *self.sliders.values(),
            widgets.HBox([self.kind, self.reset]),
            widgets.HTML("<b>Vehicle to observer transform</b>"),
            self.matrix,
        ], layout=widgets.Layout(width="360px"))

    # ---- state -------------------------------------------------------------
    def set(self, **change):
        for k in ("x", "y", "theta"):
            if k in change:
                change[k] = float(clamp(float(change[k]), LIM[k]))
        if "kind" in change and change["kind"] not in SHAPES:
            raise ValueError(f"kind must be one of {list(SHAPES)}")
        self.pose.update(change)
        self.draw()

    def _on_slider(self, k, v):
        if not self.syncing:
            self.set(**{k: float(round(v)) if k == "theta" else round2(v)})

    def draw(self):
        p = self.pose
        x, y, theta, kind = p["x"], p["y"], p["theta"], p["kind"]
        r = math.radians(theta)
        c, s = math.cos(r), math.sin(r)

        self.syncing = True
        for k in LIM:
            if abs(self.sliders[k].value - p[k]) > 1e-9:
                self.sliders[k].value = p[k]
        if self.kind.value != kind:
            self.kind.value = kind
        self.syncing = False

        if self.current_kind != kind:
            self._set_shape(kind)
        self.vtf.clear().scale(1 / S, -1 / S).rotate_deg(theta).translate(x, y)
        self.pos_line.set_data([0, x], [0, y])
        self.ref_line.set_data([x, x + KNOB_X], [y, y])
        a = np.linspace(0, r, 60)
        self.arc.set_data(x + 1.2 * np.cos(a), y + 1.2 * np.sin(a))
        self.tag.set_position((clamp(x, 3.8), y + 2.0 if y < -3.6 else y - 2.12))
        self.tag.set_text(f"({x:.2f}, {y:.2f}), {theta:g}°")

        cells = "".join(
            "<tr>" + "".join(f"<td style='padding:2px 12px;text-align:right'>{fix(v)}</td>" for v in row) + "</tr>"
            for row in self.T)
        self.matrix.value = (
            "<table style='border-left:2px solid currentColor;border-right:2px solid currentColor;"
            f"font-family:monospace;font-size:14px'>{cells}</table>"
            f"<div style='color:#4b6365'>theta = {fix(r)} rad, counterclockwise from +x</div>")

        if self.interactive:
            self.fig.canvas.draw_idle()
        else:
            with self.view:
                clear_output(wait=True)
                display(self.fig)

    # ---- dragging (ipympl only) -------------------------------------------
    def _on_press(self, e):
        if e.inaxes is not self.ax or e.button != 1 or e.xdata is None:
            return
        x, y, th = self.pose["x"], self.pose["y"], math.radians(self.pose["theta"])
        kx, ky = x + KNOB_X * math.cos(th), y + KNOB_X * math.sin(th)
        if math.hypot(e.xdata - kx, e.ydata - ky) <= KNOB_R:
            self.dragging = "knob"
        elif math.hypot(e.xdata - x, e.ydata - y) <= BODY_R:
            self.dragging = "body"
            self.grab_offset = (x - e.xdata, y - e.ydata)

    def _on_move(self, e):
        if not self.dragging or e.inaxes is not self.ax or e.xdata is None:
            return
        if self.dragging == "body":
            ox, oy = self.grab_offset
            self.set(x=round2(e.xdata + ox), y=round2(e.ydata + oy))
        else:
            ang = math.degrees(math.atan2(e.ydata - self.pose["y"], e.xdata - self.pose["x"]))
            self.set(theta=float(round(ang)) or 0.0)

    def _on_release(self, e):
        self.dragging = None

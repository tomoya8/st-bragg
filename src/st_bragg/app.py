"""Streamlit visualization of X-ray diffraction from crystal planes."""

from __future__ import annotations

from html import escape
import time
from dataclasses import dataclass
from typing import Any, Optional

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

ANIMATION_FRAME_STEP = 1.0
ANIMATION_END = 80.0
ANIMATION_DELAY_SECONDS = 0.005


@dataclass(frozen=True)
class DiffractionParameters:
    lattice_constant: float
    wavelength: float
    theta_deg: float

    @property
    def theta(self) -> float:
        return np.deg2rad(self.theta_deg)

    @property
    def wave_number(self) -> float:
        return 2 * np.pi / self.wavelength

    @property
    def path_difference(self) -> float:
        return 2 * self.lattice_constant * np.sin(self.theta)


def reflect_line(
    x: np.ndarray, y: np.ndarray, depth: float, theta: float
) -> np.ndarray:
    """Reflect an incident wave at a crystal plane, matching reflect_line.m."""
    p = 3.0
    q = p / 20
    result: list[np.ndarray] = []

    cos_theta = np.cos(theta)
    sin_theta = np.sin(theta)

    incident = x <= depth * sin_theta + p
    if np.any(incident):
        y_inc = y[incident] - depth * cos_theta
        x_inc = x[incident] * cos_theta + y_inc * sin_theta
        y_inc_rotated = -x[incident] * sin_theta + y_inc * cos_theta
        result.append(
            np.column_stack((x_inc[x_inc < q], y_inc_rotated[x_inc < q]))
        )

    reflected = x >= depth * sin_theta - p
    if np.any(reflected):
        x_ref = x[reflected] - depth * sin_theta
        x_ref_rotated = x_ref * cos_theta - y[reflected] * sin_theta
        y_ref_rotated = x_ref * sin_theta + y[reflected] * cos_theta - depth
        result.append(
            np.column_stack(
                (
                    x_ref_rotated[x_ref_rotated > -q],
                    y_ref_rotated[x_ref_rotated > -q],
                )
            )
        )

    return np.vstack(result) if result else np.empty((0, 2))


def wave_grid(
    parameters: DiffractionParameters,
) -> tuple[np.ndarray, np.ndarray]:
    """Build the fixed x-coordinates used by every animation frame."""
    lc = parameters.lattice_constant
    path_difference = parameters.path_difference
    x_upper = np.arange(-3 * lc, 3 * lc + 0.05, 0.1)
    x_lower = np.concatenate(
        (x_upper, np.arange(3 * lc, 3 * lc + path_difference + 0.05, 0.1))
    )
    return x_upper, x_lower


def wave_coordinates(
    parameters: DiffractionParameters,
    frame: float,
    grid: Optional[tuple[np.ndarray, np.ndarray]] = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return upper, lower, and summed wave coordinates for one animation frame."""
    lc = parameters.lattice_constant
    theta = parameters.theta
    k = parameters.wave_number
    path_difference = parameters.path_difference

    if grid is None:
        grid = wave_grid(parameters)
    x_upper, x_lower = grid

    upper_visible = x_upper < -3 * lc + frame
    lower_visible = x_lower < -3 * lc + frame
    x2_upper = x_upper[upper_visible]
    x1_lower = x_lower[lower_visible]

    y_upper = 1.5 * np.sin(k * (x2_upper - frame) + np.pi)
    y_lower = 1.5 * np.sin(k * (x1_lower - frame) + np.pi)
    upper = reflect_line(x2_upper, y_upper, 0, theta)
    lower = reflect_line(x1_lower, y_lower, lc, theta)

    sum_visible = x2_upper > path_difference / 2
    x_sum = x2_upper[sum_visible]
    y_sum = (
        1.5 * np.sin(k * (x_sum - frame) + np.pi)
        + 1.5 * np.sin(k * (x_sum + path_difference - frame) + np.pi)
    )
    summed = reflect_line(x_sum, y_sum, 0, theta)
    return upper, lower, summed


def create_figure(
    parameters: DiffractionParameters,
) -> tuple[plt.Figure, tuple[Any, Any, Any]]:
    """Create the static scene and reusable waveform artists."""
    lc = parameters.lattice_constant
    x_margin = max(3.0, parameters.path_difference)
    x_min = -3 * lc - x_margin
    x_max = 3 * lc + x_margin
    y_min = min(-10.0, -2 * lc - 3.0)
    y_max = 15.0

    figure, axis = plt.subplots(figsize=(11, 7))
    bgcolor = "#f2f2f2"
    axis.set_facecolor(bgcolor)
    figure.patch.set_facecolor(bgcolor)
    axis.set_xlim(x_min, x_max)
    axis.set_ylim(y_min, y_max)
    axis.axis("off")

    axis.text(
        x_min + 1,
        y_max - 1.5,
        f"θ = {parameters.theta_deg:.1f}°   d = {lc:.1f}   "
        f"λ = {parameters.wavelength:.1f}",
        fontsize=16,
    )

    for depth in (0, -lc, -2 * lc):
        axis.plot([-3 * lc, 3 * lc], [depth, depth], color="#b3b3b3", linewidth=2)

    x_path, x_lower_path = wave_grid(parameters)
    axis.plot(
        *reflect_line(x_path, np.zeros_like(x_path), 0, parameters.theta).T,
        color="#b3b3b3",
        linewidth=2,
    )
    axis.plot(
        *reflect_line(
            x_lower_path, np.zeros_like(x_lower_path), lc, parameters.theta
        ).T,
        color="#b3b3b3",
        linewidth=2,
    )

    lattice_x, lattice_y = np.meshgrid(
        np.arange(-3 * lc, 3 * lc + 0.1, lc), np.arange(-2 * lc, 0.1, lc)
    )
    axis.plot(
        lattice_x,
        lattice_y,
        "o",
        markersize=8,
        markeredgecolor="#808080",
        markerfacecolor="#808080",
    )
    axis.plot(0, 0, "o", markersize=8, color="red")
    axis.plot(0, -lc, "o", markersize=8, color="blue")

    upper_line, = axis.plot([], [], color="red", linewidth=2.5)
    lower_line, = axis.plot([], [], color="blue", linewidth=2.5)
    sum_line, = axis.plot([], [], color="green", linewidth=1.5)

    axis.text(
        x_min + 1,
        y_min + 1,
        f"Path difference Δ = 2d sinθ = {parameters.path_difference:.2f}",
        fontsize=11,
    )
    figure.tight_layout()
    return figure, (upper_line, lower_line, sum_line)


def update_figure(
    parameters: DiffractionParameters,
    frame: float,
    waveform_lines: tuple[Any, Any, Any],
    grid: Optional[tuple[np.ndarray, np.ndarray]] = None,
) -> None:
    """Update only waveform data, keeping the static scene intact."""
    upper, lower, summed = wave_coordinates(parameters, frame, grid)
    upper_line, lower_line, sum_line = waveform_lines
    upper_line.set_data(upper[:, 0], upper[:, 1])
    lower_line.set_data(lower[:, 0], lower[:, 1])
    sum_line.set_data(summed[:, 0], summed[:, 1])


def preset_angles(
    lattice_constant: float, wavelength: float
) -> tuple[Optional[float], Optional[float]]:
    """Return first-order constructive and destructive interference angles."""
    diffraction_ratio = wavelength / (2 * lattice_constant)
    no_diffraction_ratio = wavelength / (4 * lattice_constant)
    diffraction_angle = (
        float(np.rad2deg(np.arcsin(diffraction_ratio)))
        if diffraction_ratio <= 1.0
        else None
    )
    no_diffraction_angle = (
        float(np.rad2deg(np.arcsin(no_diffraction_ratio)))
        if no_diffraction_ratio <= 1.0
        else None
    )
    return diffraction_angle, no_diffraction_angle


def make_figure(
    parameters: DiffractionParameters, frame: float
) -> plt.Figure:
    """Create the crystal planes and waveforms for one animation frame."""
    figure, waveform_lines = create_figure(parameters)
    update_figure(parameters, frame, waveform_lines)
    return figure


def render_condition_metric(column: Any, label: str, value: str) -> None:
    """Render a compact diffraction-condition metric."""
    column.markdown(
        f"""
        <div style="margin-bottom: 0.5rem;">
            <div style="font-size: 0.9rem; color: #666;">{escape(label)}</div>
            <div style="font-size: 1.25rem; font-weight: 600;">
                {escape(value)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="Bragg回折の可視化", layout="wide")
    st.title("結晶面によるX線回折")
    st.caption(
        "入射波・反射波・合成波の可視化"
        "（赤: 上の面、青: 下の面、緑: 反射波の合成）"
    )

    with st.sidebar:
        st.header("パラメータ")
        lattice_constant = st.slider("格子面間隔 d", 2.0, 12.0, 8.0, 0.1)
        wavelength = st.slider("波長 λ", 1.0, 12.0, 5.0, 0.1)
        diffraction_angle, no_diffraction_angle = preset_angles(
            lattice_constant, wavelength
        )
        preset_options = ["手動設定"]
        if diffraction_angle is not None:
            preset_options.append(f"回折する ({diffraction_angle:.1f}°)")
        if no_diffraction_angle is not None:
            preset_options.append(f"回折しない ({no_diffraction_angle:.1f}°)")
        angle_preset = st.selectbox(
            "入射角 θ のプリセット",
            preset_options,
        )
        if angle_preset.startswith("回折する") and diffraction_angle is not None:
            default_theta = diffraction_angle
        elif (
            angle_preset.startswith("回折しない")
            and no_diffraction_angle is not None
        ):
            default_theta = no_diffraction_angle
        else:
            default_theta = 9.0
        if diffraction_angle is None:
            st.warning("現在の d と λ では回折条件を満たせません。")
        theta_deg = st.slider(
            "入射角 θ (°)",
            0.0,
            90.0,
            min(default_theta, 90.0),
            0.1,
            disabled=angle_preset != "手動設定",
        )
        frame = st.slider(
            "アニメーション位置",
            0.0,
            ANIMATION_END,
            0.0,
            0.1,
        )
        play = st.button("アニメーション再生", type="primary")

    parameters = DiffractionParameters(
        lattice_constant=lattice_constant,
        wavelength=wavelength,
        theta_deg=theta_deg,
    )

    plot_placeholder = st.empty()
    if play:
        grid = wave_grid(parameters)
        figure, waveform_lines = create_figure(parameters)
        for current_frame in np.arange(0.0, ANIMATION_END + 0.1, ANIMATION_FRAME_STEP):
            update_figure(parameters, current_frame, waveform_lines, grid)
            plot_placeholder.pyplot(figure, clear_figure=False)
            time.sleep(ANIMATION_DELAY_SECONDS)
        plt.close(figure)
    else:
        figure = make_figure(parameters, frame)
        plot_placeholder.pyplot(figure, clear_figure=True)
        plt.close(figure)

    path_difference = parameters.path_difference
    phase_ratio = path_difference / parameters.wavelength
    nearest_order = round(phase_ratio)
    constructive_error = abs(phase_ratio - nearest_order)
    destructive_error = abs(phase_ratio - (round(phase_ratio - 0.5) + 0.5))
    if constructive_error <= destructive_error:
        condition = f"強め合い（n ≈ {nearest_order}）"
    else:
        condition = "弱め合い"

    st.subheader("回折条件")
    metric_columns = st.columns(3)
    render_condition_metric(metric_columns[0], "光路差 Δ", f"{path_difference:.2f}")
    render_condition_metric(metric_columns[1], "n", f"{phase_ratio:.3f}")
    render_condition_metric(metric_columns[2], "判定", condition)
    st.latex(r"2d\sin\theta = n\lambda")
    with st.expander("Braggの法則について"):
        st.markdown(
            "Braggの法則では、隣り合う結晶面からの反射波の光路差が"
            "波長の整数倍になると、波が強め合って回折ピークが現れます。"
            "光路差が波長の半整数倍の場合は、反射波が弱め合います。"
        )


if __name__ == "__main__":
    main()

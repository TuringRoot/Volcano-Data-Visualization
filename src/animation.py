import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import PathPatch
from matplotlib.path import Path
import mplcursors

def random_gradient_colors(n):
    gradients = []
    for i in range(n):
        if np.random.rand() < 0.5:
            # 橙到黄
            top = (1.0, 0.6 + np.random.uniform(0,0.2), 0.0)
            bottom = (1.0, 1.0, 0.0)
        else:
            # 红到橙
            top = (1.0, 0.2 + np.random.uniform(0,0.2), 0.0)
            bottom = (1.0, 0.6 + np.random.uniform(0,0.2), 0.0)
        gradients.append((top, bottom))
    return gradients

def rounded_triangle_path(center=(0,0), size=1, radius=0.18):
    x0, y0 = center
    h = size
    w = size * 0.8
    pts = np.array([
        [x0, y0 + h],           # 顶点
        [x0 - w/2, y0],         # 左下
        [x0 + w/2, y0],         # 右下
    ])
    dirs = np.roll(pts, -1, axis=0) - pts
    dirs = dirs / np.linalg.norm(dirs, axis=1)[:,None]
    arc_pts = []
    arc_codes = []
    for i in range(3):
        p0 = pts[i]
        d_prev = dirs[i-1]
        d_next = dirs[i]
        start = p0 + d_prev * radius * size
        end = p0 + d_next * radius * size
        if i == 0:
            arc_pts.append(start)
            arc_codes.append(Path.MOVETO)
        else:
            arc_pts.append(start)
            arc_codes.append(Path.LINETO)
        arc_pts.append(p0)
        arc_codes.append(Path.CURVE3)
        arc_pts.append(end)
        arc_codes.append(Path.LINETO)
    arc_pts.append(arc_pts[0])
    arc_codes.append(Path.CLOSEPOLY)
    return Path(arc_pts, arc_codes)

def interpolate_color(top, bottom, t):
    return tuple(np.array(top) * (1-t) + np.array(bottom) * t)

def animate_flames(csv_path='data/volcano_data.csv'):
    df = pd.read_csv(csv_path)
    n = len(df)
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor('black')
    ax.set_facecolor('black')
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    for spine in ax.spines.values():
        spine.set_visible(False)

    # 标题字体
    plt.title('Global Volcanoes: Animated Data Visualization', fontsize=16, color='orange', pad=20, fontname='American Typewriter')

    base_lat = df['latitude'].values
    base_lon = df['longitude'].values
    elev = df['elevation'].values

    # 三角形整体向下偏移量
    offset_val = 0.25

    # 生成每个点的渐变色
    gradients = random_gradient_colors(n)

    # 画圆角三角形火焰
    flames = []
    flame_sizes = []
    for i in range(n):
        size = elev[i] / 180  # 更小
        flame_sizes.append(size)
        path = rounded_triangle_path(center=(base_lon[i], base_lat[i] - offset_val), size=size, radius=0.18)
        patch = PathPatch(path, facecolor=gradients[i][0], edgecolor='none', alpha=0.95, zorder=10)
        ax.add_patch(patch)
        flames.append(patch)

    # 粒子效果
    particle_x = []
    particle_y = []
    particle_c = []
    particle_s = []
    for i in range(n):
        num_particles = 60
        for _ in range(num_particles):
            angle = np.random.uniform(0, 2*np.pi)
            radius = np.random.uniform(0.05, 1.8) * elev[i]/500
            px = base_lon[i] + np.cos(angle) * radius
            py = base_lat[i] + np.sin(angle) * radius
            t = np.clip(radius / (1.8*elev[i]/500), 0, 1)
            color = interpolate_color(gradients[i][0], gradients[i][1], t)
            color = tuple(color) + (np.random.uniform(0.5, 0.9),)
            particle_c.append(color)
            particle_x.append(px)
            particle_y.append(py)
            particle_s.append(np.random.uniform(6, 14))

    particle_scat = ax.scatter(
        particle_x, particle_y,
        s=particle_s,
        c=particle_c,
        alpha=0.7,
        marker='o',
        edgecolors='none',
        zorder=5,
        picker=5  # 增大可点击区域
    )

    particle_sizes_orig = np.array(particle_s)
    particle_colors_orig = np.array(particle_c)

    def update(frame):
        offset = np.sin(frame/5 + np.arange(n)) * (elev/500)
        for i in range(n):
            size = flame_sizes[i]
            path = rounded_triangle_path(center=(base_lon[i], base_lat[i] - offset_val + offset[i]), size=size, radius=0.18)
            flames[i].set_path(path)
        # 粒子也上下微跳
        new_particle_y = []
        idx2 = 0
        for i in range(n):
            num_particles = 60
            for _ in range(num_particles):
                angle = np.random.uniform(0, 2*np.pi)
                radius = np.random.uniform(0.05, 1.8) * elev[i]/500
                py = base_lat[i] + np.sin(angle) * radius + offset[i]*np.random.uniform(0.5, 1.2)
                new_particle_y.append(py)
                idx2 += 1
        particle_scat.set_offsets(np.c_[particle_x, new_particle_y])
        return flames + [particle_scat]


    ani = FuncAnimation(fig, update, frames=120, interval=60, blit=False)
    plt.tight_layout()


    # 鼠标悬停互动（只对粒子scatter做交互）
    cursor = mplcursors.cursor(particle_scat, hover=True)

    @cursor.connect("add")
    def on_add(sel):
        px, py = sel.target
        dists = np.sqrt((np.array(base_lon)-px)**2 + (np.array(base_lat)-py)**2)
        i = np.argmin(dists)
        # 设置交互框内容，使用换行符
        sel.annotation.set_text(
            f"{df.iloc[i]['name']}\n{df.iloc[i]['country']}\nElevation: {df.iloc[i]['elevation']}m"
        )
        sel.annotation.get_bbox_patch().set(fc="midnightblue", alpha=0.7)
        sel.annotation.set_fontsize(9)
        sel.annotation.set_fontfamily('American Typewriter')
        try:
            sel.annotation.get_text().set_color('orange')
            sel.annotation.get_text().set_linespacing(1.6)
        except Exception:
            sel.annotation.set_color('orange')
            # set_linespacing 可能不可用时忽略
        # 主火焰变大
        size = flame_sizes[i] * 1.25
        path = rounded_triangle_path(center=(base_lon[i], base_lat[i] - offset_val), size=size, radius=0.18)
        flames[i].set_path(path)
        # 粒子变大变亮
        start_idx = i * 60
        end_idx = (i+1) * 60
        sizes = particle_scat.get_sizes()
        sizes[start_idx:end_idx] = particle_sizes_orig[start_idx:end_idx] * 1.5
        particle_scat.set_sizes(sizes)
        facecolors = particle_scat.get_facecolors()
        for j in range(start_idx, end_idx):
            facecolors[j, :3] = 1.0  # 变白
            facecolors[j, 3] = 1.0   # 不透明
        particle_scat.set_facecolors(facecolors)

    @cursor.connect("remove")
    def on_remove(sel):
        px, py = sel.target
        dists = np.sqrt((np.array(base_lon)-px)**2 + (np.array(base_lat)-py)**2)
        i = np.argmin(dists)
        # 恢复主火焰
        size = flame_sizes[i]
        path = rounded_triangle_path(center=(base_lon[i], base_lat[i] - offset_val), size=size, radius=0.18)
        flames[i].set_path(path)
        # 恢复粒子
        start_idx = i * 60
        end_idx = (i+1) * 60
        sizes = particle_scat.get_sizes()
        sizes[start_idx:end_idx] = particle_sizes_orig[start_idx:end_idx]
        particle_scat.set_sizes(sizes)
        facecolors = particle_scat.get_facecolors()
        for j in range(start_idx, end_idx):
            facecolors[j, :3] = particle_colors_orig[j][:3]
            facecolors[j, 3] = particle_colors_orig[j][3]
        particle_scat.set_facecolors(facecolors)

    plt.show()

if __name__ == '__main__':
    animate_flames()





import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False


def histogram_equalization_manual(gray_img):
    M, N = gray_img.shape          # 图像高度 M，宽度 N
    L = 256                        # 灰度级数
    total_pixels = M * N           # 总像素数

    # -------------------------------------------------------
    # 第一步：统计直方图
    # -------------------------------------------------------
    hist = np.zeros(L, dtype=np.int64)
    for pixel_value in gray_img.flatten():
        hist[pixel_value] += 1
    # 等价于: hist, _ = np.histogram(gray_img, bins=256, range=(0,255))

    # -------------------------------------------------------
    # 第二步：计算概率密度函数 PDF
    # -------------------------------------------------------
    pdf = hist / total_pixels      # shape: (256,)

    # -------------------------------------------------------
    # 第三步：计算累积分布函数 CDF
    # -------------------------------------------------------
    cdf = np.zeros(L, dtype=np.float64)
    cdf[0] = pdf[0]
    for r in range(1, L):
        cdf[r] = cdf[r - 1] + pdf[r]

    # -------------------------------------------------------
    # 第四步：生成映射表 s = round(cdf(r) * (L-1))
    # -------------------------------------------------------
    mapping = np.zeros(L, dtype=np.uint8)
    for r in range(L):
        mapping[r] = round(cdf[r] * (L - 1))

    # -------------------------------------------------------
    # 第五步：对原图应用映射，生成均衡化图像
    # -------------------------------------------------------
    equalized = mapping[gray_img]   # 利用 numpy 索引批量映射

    # -------------------------------------------------------
    # 计算均衡化后的直方图（供后续绘图）
    # -------------------------------------------------------
    hist_eq = np.zeros(L, dtype=np.int64)
    for pixel_value in equalized.flatten():
        hist_eq[pixel_value] += 1

    cdf_norm = cdf  # 已归一化到 [0, 1]

    return equalized, hist, hist_eq, cdf_norm, mapping


def plot_results(orig_img, eq_img, hist_orig, hist_eq, cdf_norm, save_path=None):
    """绘制对比图：原图 / 均衡图 / 直方图 / CDF"""
    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    fig.suptitle("图像直方图均衡化实验结果对比", fontsize=16, fontweight='bold')

    gray_range = np.arange(256)

    # ---- 第1行左：原始图像 ----
    axes[0, 0].imshow(orig_img, cmap='gray', vmin=0, vmax=255)
    axes[0, 0].set_title(f"原始灰度图像\n"
                         f"均值={orig_img.mean():.1f}  标准差={orig_img.std():.1f}\n"
                         f"最小值={orig_img.min()}  最大值={orig_img.max()}")
    axes[0, 0].axis('off')

    # ---- 第1行中：均衡化后图像 ----
    axes[0, 1].imshow(eq_img, cmap='gray', vmin=0, vmax=255)
    axes[0, 1].set_title(f"直方图均衡化后图像\n"
                         f"均值={eq_img.mean():.1f}  标准差={eq_img.std():.1f}\n"
                         f"最小值={eq_img.min()}  最大值={eq_img.max()}")
    axes[0, 1].axis('off')

    # ---- 第1行右：差分图（对比度增强量）----
    diff = eq_img.astype(np.int16) - orig_img.astype(np.int16)
    axes[0, 2].imshow(diff, cmap='RdBu', vmin=-128, vmax=128)
    axes[0, 2].set_title("差分图（均衡后 - 原始）\n红色=亮度增加  蓝色=亮度减少")
    axes[0, 2].axis('off')

    # ---- 第2行左：原始直方图 ----
    axes[1, 0].bar(gray_range, hist_orig, color='steelblue', width=1.0, alpha=0.8)
    axes[1, 0].set_title("原始图像直方图")
    axes[1, 0].set_xlabel("灰度级")
    axes[1, 0].set_ylabel("像素数量")
    axes[1, 0].set_xlim([0, 255])
    axes[1, 0].grid(axis='y', alpha=0.3)

    # ---- 第2行中：均衡化后直方图 ----
    axes[1, 1].bar(gray_range, hist_eq, color='tomato', width=1.0, alpha=0.8)
    axes[1, 1].set_title("均衡化后图像直方图")
    axes[1, 1].set_xlabel("灰度级")
    axes[1, 1].set_ylabel("像素数量")
    axes[1, 1].set_xlim([0, 255])
    axes[1, 1].grid(axis='y', alpha=0.3)

    # ---- 第2行右：CDF 曲线 ----
    axes[1, 2].plot(gray_range, cdf_norm, color='green', linewidth=2, label='原始CDF')
    axes[1, 2].plot([0, 255], [0, 1], 'r--', linewidth=1.5, label='理想线性CDF')
    axes[1, 2].set_title("累积分布函数 (CDF)")
    axes[1, 2].set_xlabel("灰度级")
    axes[1, 2].set_ylabel("累积概率")
    axes[1, 2].set_xlim([0, 255])
    axes[1, 2].set_ylim([0, 1])
    axes[1, 2].legend()
    axes[1, 2].grid(alpha=0.3)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"对比图已保存：{save_path}")
    plt.show()


def print_analysis(orig_img, eq_img):
    """打印量化分析指标"""
    print("=" * 55)
    print("           直方图均衡化效果量化分析")
    print("=" * 55)
    print(f"{'指标':<20} {'原始图像':>14} {'均衡化后':>14}")
    print("-" * 55)
    print(f"{'均值 (Mean)':<20} {orig_img.mean():>14.2f} {eq_img.mean():>14.2f}")
    print(f"{'标准差 (Std)':<20} {orig_img.std():>14.2f} {eq_img.std():>14.2f}")
    print(f"{'最小灰度值':<20} {int(orig_img.min()):>14d} {int(eq_img.min()):>14d}")
    print(f"{'最大灰度值':<20} {int(orig_img.max()):>14d} {int(eq_img.max()):>14d}")
    print(f"{'动态范围':<20} {int(orig_img.max()-orig_img.min()):>14d} {int(eq_img.max()-eq_img.min()):>14d}")

    # 信息熵（衡量分布均匀程度）
    def entropy(img):
        hist = np.bincount(img.flatten(), minlength=256)
        prob = hist / hist.sum()
        prob = prob[prob > 0]
        return -np.sum(prob * np.log2(prob))

    print(f"{'信息熵 (bits)':<20} {entropy(orig_img):>14.4f} {entropy(eq_img):>14.4f}")
    print("=" * 55)
    print("* 标准差越大、动态范围越大，表示对比度越高")
    print("* 信息熵越大，表示灰度分布越均匀")


# ============================================================
# 主程序入口
# ============================================================
if __name__ == "__main__":
    # ---- 1. 读取图像（OpenCV 读取为灰度图）----
    INPUT_PATH  = "input_gray.png"
    OUTPUT_PATH = "output_equalized.png"
    COMPARE_PATH = "comparison_result.png"

    img_orig = cv2.imread(INPUT_PATH, cv2.IMREAD_GRAYSCALE)
    if img_orig is None:
        raise FileNotFoundError(f"找不到图像文件：{INPUT_PATH}")

    print(f"图像加载成功，尺寸：{img_orig.shape[1]} x {img_orig.shape[0]} 像素")

    # ---- 2. 执行手动直方图均衡化 ----
    img_eq, hist_orig, hist_eq, cdf_norm, mapping = histogram_equalization_manual(img_orig)

    # ---- 3. 保存均衡化后的图像 ----
    cv2.imwrite(OUTPUT_PATH, img_eq)
    print(f"均衡化图像已保存：{OUTPUT_PATH}")

    # ---- 4. 打印量化分析 ----
    print_analysis(img_orig, img_eq)

    # ---- 5. 绘制并保存对比图 ----
    plot_results(img_orig, img_eq, hist_orig, hist_eq, cdf_norm,
                 save_path=COMPARE_PATH)

    print("\n实验完成！")

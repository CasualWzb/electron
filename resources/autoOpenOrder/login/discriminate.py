# -*- coding: utf-8 -*-
# __author__ = "zok"  362416272@qq.com
# Date: 2019-10-11  Python: 3.7


"""
pip3 install opencv-python
"""

from turtle import hideturtle
import cv2 as cv
# 新增：调试与自适应阈值所需的库
import numpy as np
from datetime import datetime
import os
# 缺口轮廓检测评分权重配置
RIGHT_BONUS_WEIGHT = 800          # 右侧大权重加成
TRIANGLE_BONUS_WEIGHT = 3000      # 三角形额外奖励
LEFT_EXCLUDE_MARGIN = 70          # 左侧排除边距
SIZE_TARGET = 50                  # 目标尺寸基准
SIZE_CLOSENESS_WEIGHT = 50        # 尺寸接近度权重
RIGHT_SMALL_BONUS_WEIGHT = 120    # 右侧小幅加成
SHAPE_CLOSENESS_WEIGHT = 1000     # 形状接近度权重

# 调试保存辅助函数
def _save_step(img, step_name: str, base: str = "el_dialog"):
    try:
        os.makedirs("screenshots", exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"screenshots/{base}_{ts}_{step_name}.png"
        ok = cv.imwrite(path, img)
        if not ok:
            print(f"保存步骤图失败: {step_name} -> {path}")
        else:
            print(f"已保存步骤图: {path}")
        return path if ok else None
    except Exception as e:
        print(f"保存步骤图异常[{step_name}]: {e}")
        return None


def get_pos(image, right_bonus_weight=None):
    """
    缺口轮廓检测（改进版）
    - 使用自适应 Canny 阈值提取边缘
    - 使用相对阈值筛选轮廓（按图像面积比例），避免固定数值不匹配
    - 保存中间步骤图便于调试
    返回：最佳候选外接矩形的左上角 x（未找到返回0）
    """
    # 空图保护
    if image is None or image.size == 0:
        print("读取图片失败: 图像为空，请检查文件路径或扩展名是否正确")
        return 0
    # 右侧加成权重：允许通过参数覆盖，否则使用全局常量
    if right_bonus_weight is None:
        right_bonus_weight = RIGHT_BONUS_WEIGHT

    # 灰度与平滑
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    blurred = cv.GaussianBlur(gray, (5, 5), 0)

    # 使用Canny边缘检测（自适应阈值）
    sigma = 0.33
    # 计算整幅图像的中值像素强度，用于自适应Canny阈值
    med = np.median(blurred)
    # 根据中值计算Canny低阈值与高阈值，sigma控制上下浮动比例
    lower = int(max(0, (1.0 - sigma) * med))
    upper = int(min(255, (1.0 + sigma) * med))
    canny = cv.Canny(blurred, lower, upper)
    # canny1 = cv.Canny(blurred, 134, 255)
    # canny2 = cv.Canny(blurred, 200, 400)
    print(f"Canny阈值: lower={lower}, upper={upper}")

    # 查找轮廓
    # contours1, hierarchy1 = cv.findContours(canny1, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    # contours2, hierarchy2 = cv.findContours(canny2, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

    # contours = contours1 + contours2
    contours, hierarchy = cv.findContours(canny, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    print(f"轮廓数量: {len(contours)}")
    # 新增：绘制“所有轮廓”的覆盖图（凸包 + 外接框 + 索引编号）
    overlay_all = image.copy()
    for i, cnt in enumerate(contours):
        x_all, y_all, w_all, h_all = cv.boundingRect(cnt)
        hull = cv.convexHull(cnt)
        # 青色凸包
        cv.drawContours(overlay_all, [hull], -1, (255, 255, 0), 1)
        # 绿色外接框
        cv.rectangle(overlay_all, (x_all, y_all), (x_all + w_all, y_all + h_all), (0, 255, 0), 1)
        # 黄色编号
        cv.putText(overlay_all, str(i), (x_all, max(0, y_all - 5)), cv.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv.LINE_AA)
    _save_step(overlay_all, "overlay_all_contours")


    # 计算候选并评分（权重判断逻辑）
    H, W = image.shape[:2]
    candidates = []
    for i, contour in enumerate(contours):
        area = cv.contourArea(contour)
        if area <= 0:
            print(f"剔除[{i}]：面积为0")
            continue
        arc = cv.arcLength(contour, True)
        x, y, w, h = cv.boundingRect(contour)
        if w > SIZE_TARGET or h > SIZE_TARGET:
            print(f"剔除[{i}]：尺寸超限 w={w}, h={h} > {SIZE_TARGET}")
            continue
        if x < LEFT_EXCLUDE_MARGIN:
            print(f"剔除[{i}]：左侧边距过滤 x={x} < {LEFT_EXCLUDE_MARGIN}")
            continue
        approx = cv.approxPolyDP(contour, 0.02 * arc, True)
        vertex_cnt = len(approx)
        is_triangle = (vertex_cnt == 3)
        extent = area / max(1.0, float(w * h))
        right_bias = (x + w / 2) / float(W)
        candidates.append((i, contour, area, arc, (x, y, w, h), vertex_cnt, is_triangle, extent))
        print(
            f"候选[{i}]: area={area:.1f} bbox=({x},{y},{w},{h}) vertices={vertex_cnt} triangle={is_triangle} extent={extent:.3f} right_bias={right_bias:.3f}"
        )

    # 选择最佳候选：面积基础 + 尺寸接近加分 + 宽高比接近1加分 + 右侧少量加分 + 三角形加成 - extent惩罚
    best = None
    best_score = -1.0
    for cid, cnt, area, arc, bbox, vertex_cnt, is_triangle, extent in candidates:
        x, y, w, h = bbox
        ar = w / max(1, h)
        right_bias = (x + w / 2) / float(W)
        triangle_bonus = TRIANGLE_BONUS_WEIGHT if is_triangle else 0.0
        extent_penalty = abs(extent - 0.5) * 500.0
        size_bonus = (max(0, SIZE_TARGET - abs(w - SIZE_TARGET)) + max(0, SIZE_TARGET - abs(h - SIZE_TARGET))) * SIZE_CLOSENESS_WEIGHT
        shape_bonus = (1.0 - min(1.0, abs(ar - 1.0))) * SHAPE_CLOSENESS_WEIGHT
        right_add = RIGHT_SMALL_BONUS_WEIGHT * right_bias
        score = area + size_bonus + shape_bonus + right_add + triangle_bonus - extent_penalty
        # print(
        #     f"候选评分[{cid}]: score={score:.2f} | area={area:.1f} +size={size_bonus:.1f} +shape={shape_bonus:.1f} +right={right_add:.1f} +tri={triangle_bonus:.1f} "
        #     f"-extent={extent_penalty:.1f} (bbox=({x},{y},{w},{h}) ar={ar:.2f} right_bias={right_bias:.3f})"
        # )
        if score > best_score:
            best_score = score
            best = (cnt, bbox, is_triangle)
    print(f"最佳候选评分: {best_score:.2f}（右侧少量加成，权重={RIGHT_SMALL_BONUS_WEIGHT}；三角形加成={TRIANGLE_BONUS_WEIGHT}）")
    # 绘制调试覆盖图
    overlay = image.copy()
    for cid, cnt, _, _, (x, y, w, h), vertex_cnt, is_triangle, _ in candidates:
        if is_triangle:
            cv.polylines(overlay, [cv.approxPolyDP(cnt, 0.02 * cv.arcLength(cnt, True), True)], True, (255, 0, 255), 2)
        else:
            cv.rectangle(overlay, (x, y), (x + w, y + h), (0, 255, 0), 1)
    if best is not None:
        best_cnt, (bx, by, bw, bh), is_tri = best
        if is_tri:
            cv.polylines(overlay, [cv.approxPolyDP(best_cnt, 0.02 * cv.arcLength(best_cnt, True), True)], True, (0, 0, 255), 3)
        else:
            cv.rectangle(overlay, (bx, by), (bx + bw, by + bh), (0, 0, 255), 2)
        _save_step(overlay, "overlay_best")
        # 可视化展示（可选）
        # try:
        #     cv.imshow('image', overlay)
        # except Exception as e:
        #     print(f"imshow失败: {e}")


        return bx
    else:
        _save_step(overlay, "overlay_none")
        return 0


if __name__ == '__main__':
    """
    这里是滑块缺口识别
    识别到后
    1。可以通过自动化工具取拖动滑块
    2。可以通过参数解析的形式生成参数提交通过验证
    """
    # 改为读取现有的 PNG 文件（此前为 .jpeg 导致读取失败）
    # 4
    img0 = cv.imread('screenshots/12.png')
    x = get_pos(img0)
    print(f"get_pos 返回 x = {x}")
    cv.waitKey(0)
    cv.destroyAllWindows()

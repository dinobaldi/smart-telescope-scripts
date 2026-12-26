#!/usr/bin/env python3
"""
align_pictures.py - two photos of the same object, one on top of the other

Different telescope, different year, different size, rotated, even mirrored: it
does not matter, the stars are the same. The script recognises them and brings
the second photo onto the first. Good for comparing two processings, two
telescopes, or for hunting a supernova.

    python align_pictures.py mine.jpg other.jpg --out compare.jpg
    python align_pictures.py before.tif after.jpg --out blink.gif
    python align_pictures.py mine.jpg other.jpg --aligned other_aligned.tif

Author: Dino Baldi - MIT license
"""
import argparse
import itertools
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.pictures import read_picture, write_picture


def find_stars(image, count):
    """Precise positions of the brightest stars of a finished picture."""
    # on a big picture the search is done at 1400 pixels, enough and quick
    shrink = min(1, 1400 / max(image.shape[:2]))
    small = cv2.resize(image, None, fx=shrink, fy=shrink, interpolation=cv2.INTER_AREA) if shrink < 1 else image
    grey = np.clip(small.mean(2) * 255, 0, 255)
    # minus the median of the surroundings: the nebula goes, the stars stay
    points = cv2.GaussianBlur(grey - cv2.medianBlur(grey.astype(np.uint8), 31), (0, 0), 1.8)
    peaks = (points == cv2.dilate(points, np.ones((13, 13), np.uint8))) & (points > np.percentile(points, 99))
    ys, xs = np.where(peaks)
    stars = []
    for i in np.argsort(-points[ys, xs])[:count]:
        y0, x0 = max(0, ys[i] - 4), max(0, xs[i] - 4)
        window = np.clip(points[y0:ys[i] + 5, x0:xs[i] + 5], 0, None)
        yy, xx = np.mgrid[y0:y0 + window.shape[0], x0:x0 + window.shape[1]]
        centre = np.array([(window * xx).sum(), (window * yy).sum()]) / window.sum()
        stars.append((centre + 0.5) / shrink - 0.5)
    return np.array(stars, np.float32).reshape(-1, 2)


def triangles(stars, neighbours=9):
    """Triangles of nearby stars, described only by their shape.

    The two ratios between the sides do not change if you move, rotate, enlarge
    or mirror the picture: they are the fingerprint of the triangle.
    """
    distance = np.linalg.norm(stars[:, None] - stars[None], axis=2)
    groups = {tuple(sorted((i, a, b))) for i in range(len(stars))
              for a, b in itertools.combinations(np.argsort(distance[i])[1:neighbours + 1], 2)}
    corners, shapes = [], []
    for i, j, k in groups:
        # every side together with the opposite corner, from shortest to longest:
        # this way the corners of two similar triangles come in the same order
        sides = sorted([(distance[j, k], i), (distance[i, k], j), (distance[i, j], k)])
        if sides[0][0] > 1e-3:
            corners.append([s[1] for s in sides])
            shapes.append([sides[0][0] / sides[2][0], sides[1][0] / sides[2][0]])
    return np.array(corners), np.array(shapes, np.float32)


def align(moving, fixed):
    """Matrix 2x3 that brings `moving` onto `fixed`, and how many stars agree."""
    a, b = find_stars(moving, 90), find_stars(fixed, 90)
    if min(len(a), len(b)) < 8:
        return None, 0
    corners_a, shapes_a = triangles(a)
    corners_b, shapes_b = triangles(b)
    pairs = [m[0] for m in cv2.BFMatcher().knnMatch(shapes_a, shapes_b, k=1)]
    pairs = sorted(pairs, key=lambda m: m.distance)[:2500]

    # Each pair of similar triangles proposes a transformation. The right one is
    # voted by all the other stars, which must fall on a star too.
    ones = np.c_[a, np.ones(len(a))]
    tolerance, best, votes = max(fixed.shape[:2]) / 500, None, 0
    for m in pairs:
        matrix = cv2.getAffineTransform(a[corners_a[m.queryIdx]], b[corners_b[m.trainIdx]])
        stretch = np.linalg.svd(matrix[:, :2])[1]
        if stretch[1] < 0.15 or stretch[0] > 6 or stretch[0] > 1.04 * stretch[1]:
            continue                # it deforms the picture: impossible for a photo
        gap = np.linalg.norm((ones @ matrix.T)[:, None] - b[None], axis=2).min(1)
        if (gap < tolerance).sum() > votes:
            votes, best = int((gap < tolerance).sum()), matrix
    if votes < 8:
        return None, votes
    # refine with many more stars, being stricter at each round
    a, b = find_stars(moving, 600), find_stars(fixed, 600)
    ones = np.c_[a, np.ones(len(a))]
    for limit in (2, 1.5, 1, 1, 0.7):
        gap = np.linalg.norm((ones @ best.T)[:, None] - b[None], axis=2)
        nearest = gap.argmin(1)
        near = gap.min(1) < limit * tolerance
        if near.sum() < 6:
            return None, votes
        best = np.linalg.lstsq(ones[near], b[nearest[near]], rcond=None)[0].T
    return best, int(near.sum())


def common_area(matrix, moving, fixed):
    """Rectangle of the fixed picture that is covered also by the other one."""
    cover = cv2.warpAffine(np.ones(moving.shape[:2], np.float32), matrix, fixed.shape[1::-1]) > 0.99
    top, bottom, left, right = 0, cover.shape[0], 0, cover.shape[1]
    # shave the side with more missing pixels until there are none left
    while bottom - top > 10 and right - left > 10:
        area = cover[top:bottom, left:right]
        missing = [1 - area[0].mean(), 1 - area[-1].mean(), 1 - area[:, 0].mean(), 1 - area[:, -1].mean()]
        worst = int(np.argmax(missing))
        if missing[worst] == 0:
            break
        top, bottom = top + (worst == 0), bottom - (worst == 1)
        left, right = left + (worst == 2), right - (worst == 3)
    return np.s_[top:bottom, left:right]


def main():
    parser = argparse.ArgumentParser(description="Align two photos of the same piece of sky on their stars.")
    parser.add_argument("first", help="this one stays still")
    parser.add_argument("second", help="this one is moved, turned and resized")
    parser.add_argument("--out", help="side by side (.jpg, .png) or animation (.gif)")
    parser.add_argument("--aligned", help="save the second photo in the geometry of the first")
    parser.add_argument("--height", type=int, default=1000, help="height of the comparison in pixels")
    args = parser.parse_args()
    if not (args.out or args.aligned):
        parser.error("tell me what to save: --out or --aligned")
    fixed, moving = read_picture(args.first), read_picture(args.second)
    matrix, stars = align(moving, fixed)
    if matrix is None:
        sys.exit(f"I could not recognise the same stars ({stars} in common). Is it the same object?")
    part = matrix[:, :2]
    scale = np.sqrt(abs(np.linalg.det(part)))
    print(f"{stars} stars in common, scale {scale:.3f}, "
          f"rotation {np.degrees(np.arctan2(part[1, 0], part[0, 0])):.1f} degrees"
          + (", mirrored" if np.linalg.det(part) < 0 else ""))
    moved = cv2.warpAffine(moving, matrix, fixed.shape[1::-1], flags=cv2.INTER_CUBIC)
    if args.aligned:
        write_picture(args.aligned, moved)
    if args.out:
        area = common_area(matrix, moving, fixed)
        pictures = [fixed[area], moved[area]]
        zoom = min(1, args.height / pictures[0].shape[0])
        pictures = [np.clip(cv2.resize(p, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_AREA), 0, 1) for p in pictures]
        if args.out.lower().endswith(".gif"):
            from PIL import Image
            frames = [Image.fromarray((p * 255).astype(np.uint8)) for p in pictures]
            frames[0].save(args.out, save_all=True, append_images=frames[1:], duration=800, loop=0)
        else:
            line = np.ones((pictures[0].shape[0], 6, 3), np.float32)
            write_picture(args.out, np.hstack([pictures[0], line, pictures[1]]))


if __name__ == "__main__":
    main()

#!/bin/sh
# Stellt die auslieferbare Website in dist/ zusammen (ohne Blender-Dateien, Renders, Backups).
# Aufruf im Projektordner: sh tools/dist.sh
set -e
cd "$(dirname "$0")/.."
rm -rf dist
mkdir -p dist/img dist/public/assets/3d/equipment dist/public/assets/projects
cp index.html impressum.html datenschutz.html 404.html robots.txt sitemap.xml site.webmanifest favicon.ico dist/
cp -r css js fonts dist/
cp img/favicon.svg img/apple-touch-icon.png img/icon-192.png img/icon-512.png img/og-image.jpg dist/img/
cp -r img/seq img/intro dist/img/
cp public/assets/3d/equipment/truck_1400.webp public/assets/3d/equipment/loader_1400.webp dist/public/assets/3d/equipment/
cp public/assets/projects/*.webp dist/public/assets/projects/
echo "dist: $(du -sh dist | cut -f1), $(find dist -type f | wc -l) Dateien"

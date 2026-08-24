#!/usr/bin/env python

import os
import re
import sys

from subprocess import check_output, call

if not len(sys.argv) >= 4:
    print('Usage: {} <input_rgb.tif> <input_label.tif> <output_label.tif>'.
          format(sys.argv[0]))
    exit()

input_rgb = sys.argv[1]
input_label = sys.argv[2]
output_label = sys.argv[3]

# Validate and sanitize file paths
def validate_file_path(path, must_exist=True):
    """Validate that path is safe and exists if required."""
    # Normalize the path to prevent traversal attacks
    normalized = os.path.abspath(os.path.realpath(path))
    
    if must_exist:
        if not os.path.isfile(normalized):
            raise ValueError(f"Input file does not exist or is not a regular file: {path}")
    else:
        # For output files, check parent directory exists
        parent_dir = os.path.dirname(normalized)
        if parent_dir and not os.path.isdir(parent_dir):
            raise ValueError(f"Output directory does not exist: {parent_dir}")
    
    return normalized

# Validate inputs
try:
    input_rgb = validate_file_path(input_rgb, must_exist=True)
    input_label = validate_file_path(input_label, must_exist=True)
    output_label = validate_file_path(output_label, must_exist=False)
except ValueError as e:
    print(f"Error: {e}")
    sys.exit(1)

# Get proj4 string
proj4 = check_output(['gdalsrsinfo', '-o', 'proj4', input_rgb], stderr=None)
proj4 = proj4[1:-2]

# Get upper left, lower right info
with open(os.devnull, 'w') as devnull:
    ullr = check_output(
        ['gdalinfo', input_rgb], stderr=devnull).decode('utf-8')
ul_re = re.compile(r'^Upper Left.*?([0-9\.]+).*?([0-9\.]+)', re.MULTILINE)
lr_re = re.compile(r'^Lower Right.*?([0-9\.]+).*?([0-9\.]+)', re.MULTILINE)
ul = re.search(ul_re, ullr)
lr = re.search(lr_re, ullr)

args = [
    'gdal_translate', '-a_srs', proj4, '-a_ullr',
    ul.group(1),
    ul.group(2),
    lr.group(1),
    lr.group(2), input_label, output_label
]

call(args)

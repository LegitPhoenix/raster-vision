#!/usr/bin/env python

import os
import re
import sys

from subprocess import check_output, call

if not len(sys.argv) >= 4:
    print('Usage: {} <input_rgb.tif> <input_label.tif> <output_label.tif>'.
          format(sys.argv[0]))
    exit()

def validate_path(path, must_exist=True):
    try:
        # Normalize and resolve the path
        normalized = os.path.realpath(os.path.abspath(path))
        # Check for null bytes
        if '\0' in path:
            return None
        # Check existence for input files
        if must_exist and not os.path.isfile(normalized):
            return None
        return normalized
    except (OSError, ValueError):
        return None

input_rgb = validate_path(sys.argv[1], must_exist=True)
if input_rgb is None:
    print('Error: Invalid or non-existent input RGB file: {}'.format(sys.argv[1]))
    sys.exit(1)

input_label = validate_path(sys.argv[2], must_exist=True)
if input_label is None:
    print('Error: Invalid or non-existent input label file: {}'.format(sys.argv[2]))
    sys.exit(1)

output_label = validate_path(sys.argv[3], must_exist=False)
if output_label is None:
    print('Error: Invalid output label path: {}'.format(sys.argv[3]))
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

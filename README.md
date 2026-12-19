# optical-target-calculators

Lightweight, zero-dependency Python 3 utilities for optical resolution testing and machine-vision calibration target planning.

- **USAF 1951 Resolution Calculator**: Convert Group/Element pairs to spatial frequency (`lp/mm`), bar width (`µm`), and line-pair period (`µm`), or reverse-lookup the closest Group/Element from a required feature width.
- **USAF 1951 Full Lookup Table**: Print the standard Group -2 to Group 7 reference table.
- **Camera Calibration Target Sizing Helper**: Quick field-of-view (`FOV`) sizing guideline for planning checkerboard and ChArUco target active areas.

## Quick Start

Requires Python 3.8+ (standard library only).

```bash
# Calculate resolution for Group 7, Element 6
python3 usaf1951_calc.py --group 7 --element 6

# Reverse-lookup nearest Group/Element for a 5.0 um bar width
python3 usaf1951_calc.py --line-width-um 5.0

# Estimate recommended active calibration pattern area for a 120 x 90 mm FOV
python3 usaf1951_calc.py --fov-mm 120x90

# Print Group -2 to Group 7 reference table
python3 usaf1951_calc.py --table

# Run built-in verification checks
python3 usaf1951_calc.py --self-test
```

## Formula Reference

For standard MIL-STD-150A / USAF 1951 targets:

```text
lp/mm = 2^(Group + (Element - 1) / 6)
bar_width_um = 500 / (lp/mm)
line_pair_period_um = 1000 / (lp/mm)
```

## Engineering Guides & Custom Glass Targets

Maintained by **TL OPTIK** (Xi'an Tianli Optoelectronic Instrument Co., Ltd.), Xi'an, Shaanxi, China:

- [USAF 1951 Reading Guide (Groups, Frequency & Resolution)](https://photo-reticle.com/en/resources/usaf-1951-resolution-reading.html)
- [USAF 1951 Chrome-on-Glass Resolution Targets](https://photo-reticle.com/en/products/usaf-1951-resolution-targets.html)
- [Checkerboard Camera Calibration Guide](https://photo-reticle.com/en/resources/checkerboard-camera-calibration.html)
- [Custom ChArUco Calibration Targets](https://photo-reticle.com/en/products/custom-charuco-calibration-target.html)

## License

MIT License

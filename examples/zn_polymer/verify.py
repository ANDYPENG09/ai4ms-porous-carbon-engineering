"""Offline checks for three specific members of Zenodo 15525104 v1."""
import csv
import hashlib
import io
import subprocess
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

SHA256 = {
    "BET.zip": "d62b2b36946883e1db5acf0241b901c5fde47140e986cde8814df8b91782b884",
    "BET/Zn_polymer.csv": "5c22e7ecb4afad56b23b3accb62bc71a200618863af40f78b6d25da17d742902",
    "XRD.zip": "4239ba2ed4cc5bfb0795711f821951d18529008461cc4a8386501ec819edecb0",
    "XRD/Zn polymer.brml": "21c9a974f9cdd40224f4e6d4072c6dc7cd18d53adbb5e2d3c76bd7fe657a9531",
    "Experiment0/RawData0.xml": "36cd4899b9dedf14fc19cca76af7b720a7034b3b1eb5c984a66be7842d202165",
    "XRD/Zn polymer_exported.xy": "7aef2097318236e226442ed49aea6ca167584d9931cff835a8077414981b8aa5",
}


def checked(name, data):
    if hashlib.sha256(data).hexdigest() != SHA256[name]:
        raise ValueError(f"SHA-256 mismatch for {name}")
    return data


def archive(directory, name):
    return ZipFile(io.BytesIO(checked(name, (directory / name).read_bytes())))


def member(zipped, name):
    return checked(name, zipped.read(name))


def verify_bet(data, points):
    rows = list(csv.reader(data.decode("ascii").splitlines()))
    if (rows[0] != ["Data file", "Zn_polymer-Portref"]
            or rows[17] != ["Sample", "Zn_polymer"]
            or rows[24] != ["Adsorptive", "N2"]
            or rows[42] != ["No", "pe/ kPa", "p0/ kPa", "p/p0", "Va/cm^3(STP) g^-1", "Mask"]
            or rows[43] != ["ADS"] or rows[66] != ["DES"]):
        raise ValueError("Unexpected run, sample, gas, basis or branch labels")
    ads, des = rows[44:66], rows[67:]
    if len(ads) != int(rows[35][1]) or len(des) != int(rows[36][1]):
        raise ValueError("Branch length mismatch")
    for row in ads + des:
        pe, p0, p = map(float, row[1:4])
        if row[5] != "1" or not (p0 > 0 and abs(pe / p0 - p) <= 0.00005):
            raise ValueError("Check mask or per-row pressure ratio")
    extracted = [(n, float(row[3]), float(row[4])) for n, row in enumerate(ads, 45)
                 if 0 < float(row[3]) <= 0.30]
    if extracted != [(n, p, v) for n, (p, v) in enumerate(points, 46)]:
        raise ValueError("ADS subset differs from the deposit")
    return {"ads_rows_including_origin": len(ads), "des_rows": len(des),
            "ads_exact_p95": any(float(r[3]) == 0.95 for r in ads)}


def xrd_deltas(seconds, factor, two_theta, counts, xy, line):
    if seconds != 229.2 or factor != 1:
        raise ValueError("Unexpected measured time or absorption factor")
    angle, rate = xy
    dx, dy = abs(angle - two_theta), abs(rate - counts / seconds)
    # One final decimal place in angle, half a final place in rate.
    if not (dx <= 0.0001 + 1e-12 and dy <= 0.0005):
        raise ValueError(f"XY and BRML differ at XY line {line}")
    return dx, dy


def verify_xrd(xml, xy):
    root = ElementTree.fromstring(xml)
    sample = root.find(".//InfoItem[@Name='SampleName']").get("Value")
    if sample != "Zn polymer":
        raise ValueError("Unexpected XRD SampleName")
    stop = float(root.findtext(".//ScanAxisInfo[@AxisId='TwoTheta']/Stop"))
    data = root.findall(".//DataRoute[@RouteFlag='Measured']/Datum")
    if len(xy) != 3750 or len(data) != len(xy):
        raise ValueError("Expected all 3750 XRD rows")
    angle_errors, rate_errors = [], []
    for line, (datum, row) in enumerate(zip(data, xy), 2):
        seconds, factor, two_theta, _, counts = map(float, datum.text.split(","))
        dx, dy = xrd_deltas(seconds, factor, two_theta, counts, row, line)
        angle_errors.append(dx)
        rate_errors.append(dy)
    return {"sample_name": sample, "rows": len(xy), "two_theta_deg": [xy[0][0], xy[-1][0]],
            "nominal_stop_deg": stop, "rows_above_stop": sum(x > stop for x, _ in xy),
            "angles_differing": sum(d > 0 for d in angle_errors),
            "max_delta_deg": round(max(angle_errors), 10), "max_delta_cps": max(rate_errors)}


def verify(directory, points, converter=None):
    with archive(directory, "BET.zip") as z:
        bet = verify_bet(member(z, "BET/Zn_polymer.csv"), points)
    with archive(directory, "XRD.zip") as z:
        export = member(z, "XRD/Zn polymer_exported.xy")
        with ZipFile(io.BytesIO(member(z, "XRD/Zn polymer.brml"))) as brml:
            xml = member(brml, "Experiment0/RawData0.xml")
    xy = [tuple(map(float, row.split())) for row in export.splitlines()[1:]]
    xrd = verify_xrd(xml, xy)
    if converter:
        script = Path(__file__).with_name("roundtrip.cjs")
        result = subprocess.run(["node", script, converter], input=export, stdout=subprocess.PIPE)
        converted = [tuple(map(float, r.split())) for r in result.stdout.splitlines()]
        if result.returncode or converted != xy:
            raise ValueError("XRD-FileConventor XY round trip failed")
        xrd["converter_round_trip_rows"] = len(xy)
    return {"bet": bet, "xrd": xrd, "identity_scope": "material label only"}

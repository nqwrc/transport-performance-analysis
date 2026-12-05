"""Pins for the headline numbers in the README and in
notebooks/01_transport_analysis.ipynb's Conclusions section, computed
against the committed, seeded data/deliveries.csv (random.seed(7) in
data/generate_data.py). If the generator changes, these will need
re-measuring and updating alongside it -- see tests/conftest.py's
load_deliveries for exactly how each column is derived.

The AM/PM slot used to come from a fixed slice, route_id.str[-5:-3], which
was right only while every van id had one digit (V1..V9). It is now the
fourth "-"-separated field; the last two tests below check it against the
booked window and against the notebook's own source line, and
test_generate_data.py runs the generator with ten vans.

Run:  pytest
"""

import inspect
import json

from tests.conftest import REPO_ROOT, load_deliveries

NOTEBOOK = REPO_ROOT / "notebooks" / "01_transport_analysis.ipynb"
SLOT_OF_WINDOW = {"08:00": "AM", "14:00": "PM"}  # generate_data.py SLOTS


def test_overall_on_time_rate(deliveries_df):
    """README 'Key Operational Findings' and the notebook's Conclusions
    both open with this number."""
    total = len(deliveries_df)
    on_time = int(deliveries_df["on_time"].sum())

    assert total == 4593
    assert on_time == 4043
    assert round(on_time / total * 100, 1) == 88.0


def test_punctuality_drift_across_stop_sequence(deliveries_df):
    """README: 'On-time rate drops from 97% at Stop 1 to 75% by Stop 7'.
    Notebook cell 7 filters to stop_seq groups with >= 50 rows before
    reading the trend off the chart; stop 7 is the last one the README's
    wording anchors on, so both ends are pinned by exact fraction here."""
    by_seq = deliveries_df.groupby("stop_seq")["on_time"].agg(["sum", "size"])
    by_seq = by_seq[by_seq["size"] >= 50]

    stop1_on_time, stop1_total = by_seq.loc[1, "sum"], by_seq.loc[1, "size"]
    stop7_on_time, stop7_total = by_seq.loc[7, "sum"], by_seq.loc[7, "size"]

    assert (stop1_on_time, stop1_total) == (747, 769)
    assert (stop7_on_time, stop7_total) == (213, 285)
    assert round(stop1_on_time / stop1_total * 100, 1) == 97.1
    assert round(stop7_on_time / stop7_total * 100, 1) == 74.7


def test_b2b_far_zone_vs_depot_city_split(deliveries_df):
    """README: 'B2B delivery windows (2h) experience severe lateness in far
    zones (61.0% in Ferrara vs 98.7% in depot city)'."""
    b2b = deliveries_df[deliveries_df["customer_type"] == "B2B"]

    fe = b2b[b2b["zone"] == "FE"]
    ra_city = b2b[b2b["zone"] == "RA-city"]

    assert (int(fe["on_time"].sum()), len(fe)) == (50, 82)
    assert (int(ra_city["on_time"].sum()), len(ra_city)) == (469, 475)
    assert round(fe["on_time"].mean() * 100, 1) == 61.0
    assert round(ra_city["on_time"].mean() * 100, 1) == 98.7


def test_cost_per_item_ranking(deliveries_df):
    """README 'Cost Normalization' and the notebook's section 2 and
    Conclusions: FE is the most expensive zone per item and FC comes right
    behind it; RN costs more than FC per delivery and less per item.
    cost_per_item is the notebook's: the mean of transport_cost_eur / n_items."""
    df = deliveries_df.assign(
        cost_per_item=deliveries_df["transport_cost_eur"] / deliveries_df["n_items"]
    )
    per_item = df.groupby("zone")["cost_per_item"].mean().round(2)
    per_delivery = df.groupby("zone")["transport_cost_eur"].mean().round(2)

    assert list(per_item.sort_values(ascending=False).index[:2]) == ["FE", "FC"]
    assert (per_item["FE"], per_item["FC"], per_item["RN"]) == (17.33, 16.43, 11.68)
    assert (per_delivery["RN"], per_delivery["FC"]) == (47.41, 37.88)
    assert round((per_delivery["RN"] / per_delivery["FC"] - 1) * 100) == 25
    assert round((1 - per_item["RN"] / per_item["FC"]) * 100) == 29


def test_slot_agrees_with_the_window_the_delivery_was_booked_in(deliveries_df):
    """The slot parsed from route_id, checked against an independent field of
    the same row: AM rounds book 08:00 windows, PM rounds 14:00 ones."""
    expected = deliveries_df["window_start"].map(SLOT_OF_WINDOW)

    assert set(deliveries_df["slot"].unique()) == {"AM", "PM"}
    assert (deliveries_df["slot"] == expected).all()


def test_the_notebook_derives_the_slot_the_same_way_as_the_tests():
    """load_deliveries mirrors the notebook's first code cell by hand. This
    pins the line where the two can silently disagree, so editing the slot
    derivation on one side only fails here instead of passing unnoticed."""

    def slot_lines(source: str) -> list[str]:
        return [
            line.split("#")[0].strip()
            for line in source.splitlines()
            if line.strip().startswith('df["slot"]')
        ]

    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    first_code_cell = next(c for c in notebook["cells"] if c["cell_type"] == "code")
    in_notebook = slot_lines("".join(first_code_cell["source"]))
    in_conftest = slot_lines(inspect.getsource(load_deliveries))

    assert len(in_notebook) == 1, in_notebook
    assert in_notebook == in_conftest

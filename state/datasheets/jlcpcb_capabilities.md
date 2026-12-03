# JLCPCB PCB capabilities: the lines this board's stack-up and plane rules use

Source: https://jlcpcb.com/capabilities/pcb-capabilities, read with a page-fetch tool on 3 Dec 2026 (the same page the critic cites in
`state/CRITIC/2026-12-03_plan_freeze.md`, Sources). The page is not saved in `refs/` (no PDF form); the quotes below are as the tool returned them,
under the page's own section headings. Re-read the page at order time: JLCPCB changes it without notice.

## PCB Specifications
- Finished Outer Layer Copper: "2-layer: 1 oz / 2 oz / 2.5 oz / 3.5 oz / 4.5oz"; "Multi-layer: 1 oz / 2 oz".
- Finished Inner Layer Copper: "0.5 oz / 1 oz / 2 oz"; "Finished copper weight of inner layer is 0.5oz by default."
- Thickness: "Thickness for FR4 are: 0.4/0.6/0.8/1.0/1.2/1.6/2.0 mm"; tolerance example "For the 1.6mm board thickness, the finished board thickness ranges from 1.44mm(T-1.6×10%) to 1.76mm(T+1.6×10%)."

## Traces
- Min. track width and spacing (2 oz), Multilayer: "0.15 / 0.15 mm (6 / 6 mil)".
- Inner layer via hole to copper clearance: "0.2mm".
- Inner layer PTH pad hole to copper clearance: "0.3mm".
- PTH annular ring: "≧0.20mm"; multilayer 1 oz "Recommended 0.20 mm or above; absolute minimum 0.15 mm"; multilayer 2 oz "0.254 mm or above".

## Drilling
- Min. via hole size / diameter, multilayer: "0.15 mm hole size / 0.25 mm via diameter".
- Average Hole Plating Thickness: "18μm".

## Soldermask
- JLCPCB Via-in-Pad Process: "This process is the default for 6-layer and above multilayer boards."

## Stack-up (https://jlcpcb.com/impedance, read 3 Dec 2026)
- Every 4-layer stack-up table on that page lists outer copper 0.035 mm and inner copper 0.0152 mm; "2oz" appears only in the selector. A named 4-layer 1.6 mm stack-up with 2 oz outer and 1 oz inner is **NOT ON FILE**: confirm the build-up with JLCPCB at order (the capability page above offers both weights for multilayer).

## NOT ON FILE
- Price and lead time of 4 layers, 1.6 mm, 2 oz outer / 1 oz inner against 1 oz / 0.5 oz on this outline (no quote taken; ground truth 8 item 7: no order, no spend).
- Inner-layer copper thickness for 1 oz finished (the impedance page lists 0.0152 mm for 0.5 oz only): calcs use 0.0304 mm ASSUMED.
- Thermal relief / plane rules: the capability page has none; the board's plane rules are this project's (`state/calcs/layer_count.md` V6g section).

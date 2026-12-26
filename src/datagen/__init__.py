import csv
import os
import random
from datetime import date, timedelta
from typing import Final

random.seed(42)


def read_dict(file_path):
    with open(file_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        return [row for row in reader]


def read_headers(file_path):
    with open(file_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.reader(csvfile)
        return next(reader)


def write_dict(file_path, data, fieldnames):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data)


# This company manufatures rubber slippers only.
company: Final[dict[str]] = {
    "Company": "Wealth Footwear Industries (Pvt) Ltd",
    "Abbr": "WF",
    "Default Currency": "LKR",
    "Country": "Sri Lanka",
    "Default Stock Valuation Method": "FIFO"
}

branches: Final[list[dict[str, str]]] = [
    {"Branch": "Nelundeniya"},
    {"Branch": "Kalagedihena"}
]

buying_status = [
    "Draft",
    "Submitted",
    "Partially Ordered",
    "Ordered",
    "Stopped",
    "Cancelled",
    "Expired"
]


def generate_purchase_items(item_groups, uoms):
    valid_groups = {g["Item Group Name"] for g in item_groups}
    valid_uoms = {u["UOM Name"] for u in uoms}

    raw_group = "Raw Material" if "Raw Material" in valid_groups else "All Item Groups"
    cons_group = "Consumable" if "Consumable" in valid_groups else raw_group

    def pick_uom(preferred, fallback="Unit"):
        return preferred if preferred in valid_uoms else fallback

    specs = [
        ("RM-RBR-001", "Natural Rubber Sheet",
         raw_group, pick_uom("Sheet"), 1650.0, 1),
        ("RM-EVA-002", "EVA Foam Sheet 12mm",
         raw_group, pick_uom("Sheet"), 1850.0, 1),
        ("RM-STR-003", "PVC Slipper Strap", raw_group, pick_uom("Piece"), 95.0, 1),
        ("RM-RBS-004", "Rubber Strap (Y-Shape)",
         raw_group, pick_uom("Piece"), 110.0, 1),
        ("RM-PIG-005", "Rubber Pigment Masterbatch",
         raw_group, pick_uom("Kg", "Unit"), 1400.0, 1),
        ("RM-ADH-006", "Rubber Contact Adhesive",
         cons_group, pick_uom("Litre", "Unit"), 2200.0, 1),
        ("RM-MLD-007", "Silicone Mold Release Spray",
         cons_group, pick_uom("Unit"), 950.0, 0),
        ("RM-LBL-008", "Slipper Size Sticker Roll",
         cons_group, pick_uom("Roll"), 450.0, 0),
        ("RM-TAG-009", "Slipper Hang Tag", cons_group, pick_uom("Piece"), 18.0, 0),
        ("RM-PKG-010", "Polybag Slipper Packaging",
         cons_group, pick_uom("Piece"), 25.0, 0),
    ]

    items = []
    for code, name, group, uom, rate, mfg in specs:
        items.append({
            "Item Code": code,
            "Item Name": name,
            "Item Group": group,
            "Default Unit of Measure": uom,
            "Maintain Stock": 1,
            "Is Fixed Asset": 0,
            "Asset Category": "",
            "Allow Sales": 0,
            "Allow Purchase": 1,
            "Standard Selling Rate": 0,
            "Brand": "",
            "Description": f"{name} for rubber slipper manufacturing",
            "Valuation Rate": rate,
            "Has Batch No": 0,
            "Has Serial No": 0,
            "Include Item In Manufacturing": mfg,
        })
    return items


def normalize_color(raw_color):
    color = (raw_color or "").strip().upper()
    if not color:
        return ""
    mapping = {
        "C/BLUE": "Blue",
        "N/BLUE": "Navy",
    }
    if color in mapping:
        return mapping[color]
    if "/" in color:
        color = color.split("/", 1)[0].strip()
    return color.title()


def generate_item_attributes():
    catalog_files = [
        "csv/product_catalog/gents.csv",
        "csv/product_catalog/kids.csv",
        "csv/product_catalog/ladies.csv",
    ]
    colors = []
    seen_colors = set()
    sizes = []

    for path in catalog_files:
        for row in read_dict(path):
            color = normalize_color(row.get("SHOE CLR"))
            if color and color not in seen_colors:
                seen_colors.add(color)
                colors.append(color)
            size_str = (row.get("SIZE") or "").strip()
            if size_str.isdigit():
                sizes.append(int(size_str))

    min_size = float(min(sizes)) if sizes else 1.0
    max_size = float(max(sizes)) if sizes else 13.0

    rows = []
    for idx, color in enumerate(colors):
        abbr = "".join(ch for ch in color.upper() if ch.isalnum())[:3]
        if idx == 0:
            rows.append({
                "Attribute Name": "Colour",
                "Numeric Values": 0,
                "Disabled": 0,
                "From Range": 0.0,
                "Increment": 0.0,
                "To Range": 0.0,
                "Attribute Value (Item Attribute Values)": color,
                "Abbreviation (Item Attribute Values)": abbr,
            })
        else:
            rows.append({
                "Attribute Name": "",
                "Numeric Values": "",
                "Disabled": "",
                "From Range": "",
                "Increment": "",
                "To Range": "",
                "Attribute Value (Item Attribute Values)": color,
                "Abbreviation (Item Attribute Values)": abbr,
            })

    rows.append({
        "Attribute Name": "Size",
        "Numeric Values": 1,
        "Disabled": 0,
        "From Range": min_size,
        "Increment": 1.0,
        "To Range": max_size,
        "Attribute Value (Item Attribute Values)": "",
        "Abbreviation (Item Attribute Values)": "",
    })
    return rows, min_size, max_size


def generate_selling_items(item_groups, uoms, min_size, max_size):
    valid_groups = {g["Item Group Name"] for g in item_groups}
    valid_uoms = {u["UOM Name"] for u in uoms}

    prod_group = "Products" if "Products" in valid_groups else "All Item Groups"
    uom = "Pair" if "Pair" in valid_uoms else "Unit"

    catalog_files = [
        ("Gents", "csv/product_catalog/gents.csv"),
        ("Kids", "csv/product_catalog/kids.csv"),
        ("Ladies", "csv/product_catalog/ladies.csv"),
    ]

    templates = {}
    template_colors = {}
    raw_variants = []
    seen_codes = set()

    for category, path in catalog_files:
        for row in read_dict(path):
            code = (row.get("FINAL CODE") or "").strip()
            item_id = (row.get("ITEM ID") or "").strip()
            if not code or not item_id or code in seen_codes:
                continue
            seen_codes.add(code)

            wealth_id = (row.get("WEALTH ID") or "WR").strip()
            template_code = f"{wealth_id}-{item_id}"
            color = normalize_color(row.get("SHOE CLR"))
            size_str = (row.get("SIZE") or "").strip()
            size_val = str(int(size_str)) if size_str.isdigit() else size_str
            style = (row.get("SHOE STYLE / DESIGN") or "").strip()
            strap = (row.get("STRAP SUP & CLR") or "").strip()
            price_str = (row.get("PRICE\nRs.") or "0").replace(",", "").strip()
            selling_rate = float(price_str) if price_str else 0.0
            val_rate = round(selling_rate * 0.6, 2)

            if template_code not in templates:
                templates[template_code] = {
                    "name": f"{category} {item_id}",
                    "selling_rate": selling_rate,
                    "val_rate": val_rate,
                    "strap": strap,
                    "style": style,
                }
                template_colors[template_code] = set()
            if color:
                template_colors[template_code].add(color)

            name_parts = [category, item_id, color,
                          f"Size {size_val}" if size_val else ""]
            name = " ".join(p for p in name_parts if p)
            desc_parts = [name]
            if style:
                desc_parts.append(f"Style: {style}")
            if strap:
                desc_parts.append(f"Strap: {strap}")
            desc = " | ".join(desc_parts)

            raw_variants.append({
                "template_code": template_code,
                "code": code,
                "name": name,
                "selling_rate": selling_rate,
                "val_rate": val_rate,
                "desc": desc,
                "color": color,
                "size_val": size_val,
            })

    rows = []
    for template_code, info in templates.items():
        has_multi_color = len(template_colors[template_code]) > 1
        desc_parts = [info["name"]]
        if info["style"]:
            desc_parts.append(f"Style: {info['style']}")
        if info["strap"]:
            desc_parts.append(f"Strap: {info['strap']}")
        base_template = {
            "Item Code": template_code,
            "Item Name": info["name"],
            "Item Group": prod_group,
            "Default Unit of Measure": uom,
            "Maintain Stock": 1,
            "Is Fixed Asset": 0,
            "Asset Category": "",
            "Allow Sales": 1,
            "Allow Purchase": 0,
            "Standard Selling Rate": info["selling_rate"],
            "Brand": "Wealth Footwear",
            "Description": " | ".join(desc_parts),
            "Valuation Rate": info["val_rate"],
            "Has Batch No": 0,
            "Has Serial No": 0,
            "Include Item In Manufacturing": 1,
            "Has Variants": 1,
            "Variant Of": "",
            "Variant Based On": "Item Attribute",
            "Country of Origin": "Sri Lanka",
            "Variant Of (Variant Attributes)": "",
        }
        if has_multi_color:
            base_template.update({
                "Attribute (Variant Attributes)": "Colour",
                "Attribute Value (Variant Attributes)": "",
                "Numeric Values (Variant Attributes)": 0,
                "Disabled (Variant Attributes)": 0,
                "From Range (Variant Attributes)": 0.0,
                "Increment (Variant Attributes)": 0.0,
                "To Range (Variant Attributes)": 0.0,
            })
            rows.append(base_template)
            rows.append({
                "Variant Of (Variant Attributes)": "",
                "Attribute (Variant Attributes)": "Size",
                "Attribute Value (Variant Attributes)": "",
                "Numeric Values (Variant Attributes)": 1,
                "Disabled (Variant Attributes)": 0,
                "From Range (Variant Attributes)": min_size,
                "Increment (Variant Attributes)": 1.0,
                "To Range (Variant Attributes)": max_size,
            })
        else:
            base_template.update({
                "Attribute (Variant Attributes)": "Size",
                "Attribute Value (Variant Attributes)": "",
                "Numeric Values (Variant Attributes)": 1,
                "Disabled (Variant Attributes)": 0,
                "From Range (Variant Attributes)": min_size,
                "Increment (Variant Attributes)": 1.0,
                "To Range (Variant Attributes)": max_size,
            })
            rows.append(base_template)

    for v in raw_variants:
        template_code = v["template_code"]
        has_multi_color = len(template_colors[template_code]) > 1
        base_variant = {
            "Item Code": v["code"],
            "Item Name": v["name"],
            "Item Group": prod_group,
            "Default Unit of Measure": uom,
            "Maintain Stock": 1,
            "Is Fixed Asset": 0,
            "Asset Category": "",
            "Allow Sales": 1,
            "Allow Purchase": 0,
            "Standard Selling Rate": v["selling_rate"],
            "Brand": "Wealth Footwear",
            "Description": v["desc"],
            "Valuation Rate": v["val_rate"],
            "Has Batch No": 0,
            "Has Serial No": 0,
            "Include Item In Manufacturing": 1,
            "Has Variants": 0,
            "Variant Of": template_code,
            "Variant Based On": "Item Attribute",
            "Country of Origin": "Sri Lanka",
            "Variant Of (Variant Attributes)": template_code,
        }
        if has_multi_color:
            base_variant.update({
                "Attribute (Variant Attributes)": "Colour",
                "Attribute Value (Variant Attributes)": v["color"],
                "Numeric Values (Variant Attributes)": 0,
                "Disabled (Variant Attributes)": 0,
                "From Range (Variant Attributes)": 0.0,
                "Increment (Variant Attributes)": 0.0,
                "To Range (Variant Attributes)": 0.0,
            })
            rows.append(base_variant)
            rows.append({
                "Variant Of (Variant Attributes)": template_code,
                "Attribute (Variant Attributes)": "Size",
                "Attribute Value (Variant Attributes)": v["size_val"],
                "Numeric Values (Variant Attributes)": 0,
                "Disabled (Variant Attributes)": 0,
                "From Range (Variant Attributes)": 0.0,
                "Increment (Variant Attributes)": 0.0,
                "To Range (Variant Attributes)": 0.0,
            })
        else:
            base_variant.update({
                "Attribute (Variant Attributes)": "Size",
                "Attribute Value (Variant Attributes)": v["size_val"],
                "Numeric Values (Variant Attributes)": 0,
                "Disabled (Variant Attributes)": 0,
                "From Range (Variant Attributes)": 0.0,
                "Increment (Variant Attributes)": 0.0,
                "To Range (Variant Attributes)": 0.0,
            })
            rows.append(base_variant)

    return rows


def generate_suppliers(company_name):
    supplier_specs = [
        ("Lanka Natural Rubber & Latex (Pvt) Ltd",
         "Raw Material", "Kalutara", "Western"),
        ("Biyagama Polymer & EVA Industries",
         "Raw Material", "Biyagama", "Western"),
        ("Ceylon PVC & Rubber Straps Co.", "Raw Material", "Negombo", "Western"),
        ("Colombo Pigments & Chemicals (Pvt) Ltd",
         "Raw Material", "Colombo", "Western"),
        ("Sabaragamuwa Adhesives & Solvents",
         "Raw Material", "Ratnapura", "Sabaragamuwa"),
        ("Kandy Packaging & Labels (Pvt) Ltd", "Local", "Kandy", "Central"),
    ]

    first_names = ["Kasun", "Nimal", "Saman", "Ruwan", "Chaminda", "Dilshan"]
    last_names = ["Perera", "Silva", "Fernando",
                  "Jayawardena", "Bandara", "Rajapaksa"]
    streets = [
        "120 Galle Road",
        "45 Kandy Road",
        "78 Negombo Road",
        "15 High Level Road",
        "210 Nawala Road",
        "88 Peradeniya Road",
    ]

    suppliers = []
    for idx, (name, group, city, province) in enumerate(supplier_specs):
        first_name = first_names[idx % len(first_names)]
        last_name = last_names[idx % len(last_names)]
        street = streets[idx % len(streets)]
        email = f"{first_name.lower()}.{last_name.lower()}@{name.split()[0].lower()}.lk"
        phone = f"+94 11 {random.randint(2000000, 2999999)}"
        mobile = f"+94 77 {random.randint(1000000, 9999999)}"
        suppliers.append({
            "Supplier Name": name,
            "Supplier Type": "Company",
            "Supplier Group": group,
            "Country": "Sri Lanka",
            "Billing Currency": "LKR",
            "Price List": "Standard Buying",
            "Payment Terms Template": "",
            "Tax ID": f"TIN-{random.randint(100000000, 999999999)}",
            "Tax Category": "",
            "Tax Withholding Category": "",
            "Company (Per-Company Accounts)": company_name,
            "Company (Allowed to transact with)": company_name,
            "Company (Allowed Companies)": company_name,
            "User (Supplier Portal Users)": "",
            "First Name (Contact)": first_name,
            "Last Name (Contact)": last_name,
            "Email Address (Contact)": email,
            "Designation (Contact)": "Sales Manager",
            "Mobile No (Contact)": mobile,
            "Company Name (Contact)": name,
            "Is Primary Contact (Contact)": 1,
            "Address Title (Address)": f"{name} - Billing",
            "Address Type (Address)": "Billing",
            "Address Line 1 (Address)": street,
            "Address Line 2 (Address)": "",
            "City/Town (Address)": city,
            "State/Province (Address)": province,
            "Country (Address)": "Sri Lanka",
            "Postal Code (Address)": str(random.randint(10000, 80000)),
            "Email Address (Address)": email,
            "Phone (Address)": phone,
            "Preferred Billing Address (Address)": 1,
            "Preferred Shipping Address (Address)": 1,
        })
    return suppliers


def generate_buying_transactions(company_name, abbr, suppliers, items):
    quotations = []
    orders = []
    invoices = []
    payments = []

    sq_idx = 1
    po_idx = 1
    pi_idx = 1
    pe_idx = 1

    modes_of_payment = ["Bank Draft", "Wire Transfer", "Cash"]

    for month in range(1, 13):
        # 4 procurement cycles per month across 2026
        for cycle in range(4):
            day = min(28, 3 + cycle * 7 + random.randint(0, 2))
            sq_date = date(2026, month, day)
            po_date = sq_date + timedelta(days=2)
            req_date = po_date + timedelta(days=7)
            pi_date = min(date(2026, 12, 31), po_date + timedelta(days=5))
            due_date = pi_date + timedelta(days=30)
            pe_date = min(date(2026, 12, 31), pi_date +
                          timedelta(days=random.randint(3, 10)))

            supplier = random.choice(suppliers)["Supplier Name"]
            selected_items = random.sample(items, k=random.randint(1, 3))

            sq_series = f"PUR-SQTN-2026-{sq_idx:05d}"
            po_series = f"PUR-ORD-2026-{po_idx:05d}"
            pi_series = f"ACC-PINV-2026-{pi_idx:05d}"
            pe_series = f"ACC-PAY-2026-{pe_idx:05d}"

            sq_idx += 1
            po_idx += 1
            pi_idx += 1
            pe_idx += 1

            sinv_no = f"SINV-{month:02d}{cycle + 1}-{random.randint(1000, 9999)}"
            total_amount = 0.0

            quotations.append({
                "ID": sq_series,
                "Supplier": supplier,
                "Company": company_name,
                "Status": "Ordered",
                "Date": sq_date.isoformat(),
                "Currency": "LKR",
                "Exchange Rate": 1
            })

            orders.append({
                "ID": po_series,
                "Supplier": supplier,
                "Date": po_date.isoformat(),
                "Required By": req_date.isoformat(),
                "Company": company_name,
                "Currency": "LKR",
                "Exchange Rate": 1,
                "Status": "Completed"
            })

            invoices.append({
                "ID": pi_series,
                "Supplier": supplier,
                "Posting Date": pi_date.isoformat(),
                "Edit Posting Date and Time": 1,
                "Due Date": due_date.isoformat(),
                "Supplier Invoice No": sinv_no,
                "Supplier Invoice Date": pi_date.isoformat(),
                "Credit To": f"Creditors - {abbr}",
            })

            for item in selected_items:
                qty = random.randint(20, 200)
                base_rate = float(item["Valuation Rate"])
                rate = float(round(base_rate * random.uniform(0.95, 1.05)))
                amount = float(round(qty * rate, 2))
                total_amount += amount

                quotations.append({
                    "Item Code (Items)": item["Item Code"],
                    "Quantity (Items)": qty,
                    "Stock UOM (Items)": item["Default Unit of Measure"],
                    "UOM (Items)": item["Default Unit of Measure"],
                    "UOM Conversion Factor (Items)": 1,
                    "Rate (Company Currency) (Items)": rate,
                    "Amount (Company Currency) (Items)": amount,
                    "Ordered Qty (Items)": qty,
                })

                orders.append({
                    "Item Code (Items)": item["Item Code"],
                    "Item Name (Items)": item["Item Name"],
                    "Required By (Items)": req_date.isoformat(),
                    "Quantity (Items)": qty,
                    "Stock UOM (Items)": item["Default Unit of Measure"],
                    "UOM (Items)": item["Default Unit of Measure"],
                    "UOM Conversion Factor (Items)": 1,
                    "Rate (Items)": rate,
                    "Rate (Company Currency) (Items)": rate,
                    "Amount (Company Currency) (Items)": amount,
                })

                invoices.append({
                    "Item (Items)": item["Item Code"],
                    "Item Name (Items)": item["Item Name"],
                    "Accepted Qty (Items)": qty,
                    "UOM (Items)": item["Default Unit of Measure"],
                    "UOM Conversion Factor (Items)": 1,
                    "Accepted Qty in Stock UOM (Items)": qty,
                    "Rate (Items)": rate,
                    "Amount (Items)": amount,
                    "Rate (Company Currency) (Items)": rate,
                    "Amount (Company Currency) (Items)": amount,
                })

            total_amount = round(total_amount, 2) + 2
            mode = random.choice(modes_of_payment)
            paid_from = f"Cash - {abbr}" if mode == "Cash" else f"Bank - {abbr}"
            payments.append({
                "ID": pe_series,
                "Payment Type": "Pay",
                "Posting Date": pe_date.isoformat(),
                "Company": company_name,
                "Mode of Payment": mode,
                "Party Type": "Supplier",
                "Party": supplier,
                "Account Paid From": paid_from,
                "Account Currency (From)": "LKR",
                "Cheque/Reference No": f"REF-2026-{pe_idx:04d}",
                "Account Paid To": f"Creditors - {abbr}",
                "Account Currency (To)": "LKR",
                "Cheque/Reference Date": pe_date.isoformat(),
                "Paid Amount": total_amount,
                "Source Exchange Rate": 1,
                "Paid Amount (Company Currency)": total_amount,
                "Received Amount": total_amount,
                "Target Exchange Rate": 1,
                "Received Amount (Company Currency)": total_amount,
                "Paid From Account Type": "Cash" if mode == "Cash" else "Bank",
                "Paid To Account Type": "Payable",
                "Paid Amount After Tax": total_amount,
                "Paid Amount After Tax (Company Currency)": total_amount,
                "Received Amount After Tax": total_amount,
                "Received Amount After Tax (Company Currency)": total_amount,
                "Total Allocated Amount": total_amount,
                "Total Allocated Amount (Company Currency)": total_amount,
                "Unallocated Amount": 0.0,
                "Difference Amount (Company Currency)": 0.0,
                "Type (Payment References)": "Purchase Invoice",
                "Name (Payment References)": pi_series,
                "Due Date (Payment References)": due_date.isoformat(),
                "Supplier Invoice No (Payment References)": sinv_no,
                "Grand Total (Payment References)": total_amount,
                "Outstanding (Payment References)": total_amount,
                "Allocated (Payment References)": total_amount,
                "Exchange Rate (Payment References)": 1.0,
                "Exchange Gain/Loss (Payment References)": 0.0,
                "Account (Payment References)": f"Creditors - {abbr}",
            })

    return quotations, orders, invoices, payments


def main():
    # "Department","Parent Department","Company","Is Group"
    departments = read_dict("csv/company/Department.csv")
    designations = read_dict("csv/company/Designation.csv")
    write_dict("generated/company/Company.csv", [company], company.keys())
    write_dict("generated/company/Branch.csv", branches, branches[0].keys())

    item_groups = read_dict("csv/stock/Item Group.csv")
    uoms = read_dict("csv/stock/UOM.csv")

    item_attributes, min_size, max_size = generate_item_attributes()
    items = generate_purchase_items(item_groups, uoms)
    selling_items = generate_selling_items(
        item_groups, uoms, min_size, max_size)
    suppliers = generate_suppliers(company["Company"])
    quotations, orders, invoices, payments = generate_buying_transactions(
        company["Company"], company["Abbr"], suppliers, items
    )

    write_dict("generated/stock/Item Attribute.csv", item_attributes,
               read_headers("csv/stock/Item Attribute.csv"))
    write_dict("generated/buying/Item.csv", items,
               read_headers("csv/buying/Item.csv"))
    write_dict("generated/selling/Item.csv", selling_items,
               read_headers("csv/selling/Item.csv"))
    write_dict("generated/buying/Supplier.csv", suppliers,
               read_headers("csv/buying/Supplier.csv"))
    write_dict("generated/buying/Supplier Quotation.csv", quotations,
               read_headers("csv/buying/Supplier Quotation.csv"))
    write_dict("generated/buying/Purchase Order.csv", orders,
               read_headers("csv/buying/Purchase Order.csv"))
    write_dict("generated/buying/Purchase Invoice.csv", invoices,
               read_headers("csv/buying/Purchase Invoice.csv"))
    write_dict("generated/buying/Payment Entry.csv", payments,
               read_headers("csv/buying/Payment Entry.csv"))

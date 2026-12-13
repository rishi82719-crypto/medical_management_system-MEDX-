"""
MEDX — Smart Pharmacy Console (Cursor-Interactive Streamlit UI)
---------------------------------------------------------------
Features a sleek Red & Green pharmacy console with sidebar navigation
and a crisp, high-definition cursor-driven 3D stage (capsules, tablets,
and syrup bottles that follow, tilt, illuminate, and spin with your cursor),
backed by `medical.json`.

Run with:
    pip install streamlit
    streamlit run medical_app.py
"""

from datetime import datetime, timedelta
import json
from pathlib import Path
import random
import string

import streamlit as st
import streamlit.components.v1 as components


# =============================================================================
# 1. Core Medical Backend (100% Compatible with original medical.json schema)
# =============================================================================
class Medical:
    database = Path("medical.json")

    def __init__(self):
        self.data = self.load_data()

    @classmethod
    def load_data(cls):
        default_data = {"medicines": [], "customers": []}
        if cls.database.exists():
            content = cls.database.read_text(encoding="utf-8").strip()
            if content:
                loaded = json.loads(content)
                loaded.setdefault("medicines", [])
                loaded.setdefault("customers", [])
                return loaded
        cls.database.write_text(
            json.dumps(default_data, indent=4), encoding="utf-8"
        )
        return default_data

    def save_data(self):
        self.database.write_text(
            json.dumps(self.data, indent=4, default=str), encoding="utf-8"
        )

    def gen_id(self, prefix="MED"):
        existing_ids = {
            item["id"]
            for item in self.data["medicines"] + self.data["customers"]
            if "id" in item
        }
        while True:
            random_id = "".join(
                random.choice(string.ascii_uppercase + string.digits)
                for _ in range(4)
            )
            candidate = f"{prefix}-{random_id}"
            if candidate not in existing_ids:
                return candidate

    @staticmethod
    def parse_expiry(expiry_str: str) -> datetime:
        return datetime.strptime(expiry_str, "%Y-%m-%d")

    def add_medicine(
        self,
        name: str,
        batch: str,
        quantity: int,
        mrp: float,
        expiry: str,
        update_mrp_if_exists: bool = False,
    ):
        name = name.strip()
        batch = batch.strip()
        expiry = expiry.strip()

        if not name or not batch or quantity <= 0 or mrp <= 0:
            return False, "Invalid input! Name, batch, positive quantity, and positive MRP are required."

        try:
            expiry_dt = self.parse_expiry(expiry)
        except ValueError:
            return False, "Invalid expiry date format! Use YYYY-MM-DD."

        if expiry_dt <= datetime.now():
            return False, "Medicine is already expired!"

        for med in self.data["medicines"]:
            if (
                med["name"].lower() == name.lower()
                and med["batch"].lower() == batch.lower()
            ):
                if med["expiry"] != expiry:
                    return (
                        False,
                        "Same batch cannot have a different expiry! Use a new batch number.",
                    )

                mrp_note = ""
                if med["mrp"] != mrp:
                    if update_mrp_if_exists:
                        old_mrp = med["mrp"]
                        med["mrp"] = round(float(mrp), 2)
                        mrp_note = f" MRP updated from {old_mrp:.2f} to {med['mrp']:.2f}."
                    else:
                        mrp_note = f" Kept existing MRP ({med['mrp']:.2f})."

                med["quantity"] += int(quantity)
                self.save_data()
                return (
                    True,
                    f"Batch '{batch}' found — quantity updated to {med['quantity']}.{mrp_note}",
                )

        medicine = {
            "id": self.gen_id("MED"),
            "name": name,
            "batch": batch,
            "quantity": int(quantity),
            "mrp": round(float(mrp), 2),
            "expiry": expiry,
            "added_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.data["medicines"].append(medicine)
        self.save_data()
        return True, f"Medicine '{name}' added successfully (ID: {medicine['id']})."

    def search_medicines(self, keyword: str):
        kw = keyword.strip().lower()
        found = [
            m
            for m in self.data["medicines"]
            if not kw
            or kw in m["name"].lower()
            or kw in m["batch"].lower()
            or kw in m["id"].lower()
        ]
        found.sort(key=lambda m: m["expiry"])
        return found

    def get_sellable_medicines(self, keyword: str = ""):
        today = datetime.now()
        kw = keyword.strip().lower()
        available = [
            m
            for m in self.data["medicines"]
            if (not kw or kw in m["name"].lower())
            and m["quantity"] > 0
            and self.parse_expiry(m["expiry"]) > today
        ]
        available.sort(key=lambda m: m["expiry"])
        return available

    def sell_medicine(
        self,
        med_id: str,
        qty: int,
        discount: float = 0.0,
        cust_phone: str = "",
    ):
        today = datetime.now()
        medicine = next(
            (
                m
                for m in self.data["medicines"]
                if m["id"] == med_id
                and m["quantity"] > 0
                and self.parse_expiry(m["expiry"]) > today
            ),
            None,
        )
        if medicine is None:
            return False, "Invalid or unavailable medicine batch ID!", None

        if qty <= 0:
            return False, "Quantity must be greater than 0!", None

        if qty > medicine["quantity"]:
            return (
                False,
                f"Only {medicine['quantity']} unit(s) available in this batch!",
                None,
            )

        discount_note = ""
        if discount < 0 or discount > 20:
            discount = 0.0
            discount_note = " (Discount must be between 0% and 20%; no discount applied.)"

        medicine["quantity"] -= int(qty)

        subtotal = qty * medicine["mrp"]
        discount_amount = subtotal * discount / 100.0
        final_total = subtotal - discount_amount

        cust_phone = cust_phone.strip()
        linked_customer = None
        if cust_phone:
            for c in self.data["customers"]:
                if c["phone"] == cust_phone:
                    c["purchases"].append(
                        {
                            "medicine": medicine["name"],
                            "batch": medicine["batch"],
                            "quantity": int(qty),
                            "MRP": medicine["mrp"],
                            "Paid": round(final_total, 2),
                            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        }
                    )
                    linked_customer = c["name"]
                    break

        self.save_data()

        bill_lines = [
            "------------- BILL -------------",
            f"Medicine : {medicine['name']}",
            f"Batch    : {medicine['batch']}",
            f"Quantity : {qty}",
            f"MRP      : {medicine['mrp']:.2f}",
            f"Subtotal : {subtotal:.2f}",
            f"Discount : {discount:.1f}% (-{discount_amount:.2f})",
            "--------------------------------",
            f"Total    : {final_total:.2f}",
            "--------------------------------",
            "-----Thank You For Shopping-----",
            "-------Keep Visiting Us---------",
        ]
        if linked_customer:
            bill_lines.append(f"Customer : {linked_customer} ({cust_phone})")

        msg = f"Sold {qty} x {medicine['name']} for {final_total:.2f}.{discount_note}"
        return True, msg, "\n".join(bill_lines)

    def get_expired_medicines(self):
        today = datetime.now()
        expired = [
            m
            for m in self.data["medicines"]
            if self.parse_expiry(m["expiry"]) <= today
        ]
        expired.sort(key=lambda m: m["expiry"])
        return expired

    def get_near_expired_medicines(self, days: int = 30):
        today = datetime.now()
        limit = today + timedelta(days=days)
        near = [
            m
            for m in self.data["medicines"]
            if today < self.parse_expiry(m["expiry"]) <= limit
        ]
        near.sort(key=lambda m: m["expiry"])
        return near

    def update_stock(self, med_id: str, qty_to_add: int, new_mrp=None):
        medicine = next(
            (m for m in self.data["medicines"] if m["id"] == med_id), None
        )
        if medicine is None:
            return False, "Invalid medicine ID!"

        if self.parse_expiry(medicine["expiry"]) <= datetime.now():
            return False, "This batch is expired — cannot add stock!"

        if qty_to_add <= 0:
            return False, "Quantity to add must be greater than 0!"

        if new_mrp is not None and new_mrp > 0:
            medicine["mrp"] = round(float(new_mrp), 2)

        medicine["quantity"] += int(qty_to_add)
        self.save_data()
        return (
            True,
            f"Stock updated for '{medicine['name']}' (Batch {medicine['batch']}). New quantity: {medicine['quantity']}.",
        )

    def delete_medicine(self, med_id: str):
        medicine = next(
            (m for m in self.data["medicines"] if m["id"] == med_id), None
        )
        if medicine is None:
            return False, "Invalid medicine ID!"

        self.data["medicines"].remove(medicine)
        self.save_data()
        return (
            True,
            f"Deleted '{medicine['name']}' (Batch {medicine['batch']}) successfully!",
        )

    def add_customer(self, name: str, phone: str):
        name = name.strip()
        phone = phone.strip()
        if not name or not phone.isdigit():
            return False, "Invalid input! Enter a valid name and numeric phone number."

        if any(c["phone"] == phone for c in self.data["customers"]):
            return False, f"A customer with phone '{phone}' already exists."

        customer = {
            "id": self.gen_id("CUS"),
            "name": name,
            "phone": phone,
            "purchases": [],
        }
        self.data["customers"].append(customer)
        self.save_data()
        return True, f"Customer '{name}' added successfully (ID: {customer['id']})."

    def get_customer_by_phone(self, phone: str):
        phone = phone.strip()
        return next(
            (c for c in self.data["customers"] if c["phone"] == phone), None
        )

    def build_customer_report(self, phone: str, save_file: bool = True):
        customer = self.get_customer_by_phone(phone)
        if customer is None:
            return False, "Customer not found.", None, None

        lines = [
            "=" * 70,
            "MEDX PHARMACY - CUSTOMER PURCHASE REPORT",
            f"Generated on : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 70,
            f"Customer ID  : {customer['id']}",
            f"Name         : {customer['name']}",
            f"Phone        : {customer['phone']}",
            "-" * 75,
        ]

        if not customer["purchases"]:
            lines.append("No purchases yet.")
        else:
            lines.append(
                f"{'Date':<20} {'Medicine':<20} {'Batch':<10} {'Qty':<5} {'MRP':<10} Paid"
            )
            lines.append("-" * 75)
            grand_total = 0.0
            for p in customer["purchases"]:
                lines.append(
                    f"{p['date']:<20} {p['medicine'][:19]:<20} {p['batch']:<10} "
                    f"{p['quantity']:<5} {p['MRP']:<10.2f} {p['Paid']:.2f}"
                )
                grand_total += p["Paid"]
            lines.append("-" * 75)
            lines.append(
                f"Total purchases: {len(customer['purchases'])}    Total spent: {grand_total:.2f}"
            )

        lines.append("=" * 70)
        report = "\n".join(lines)
        filename = f"customer_{customer['phone']}.txt"
        if save_file:
            Path(filename).write_text(report, encoding="utf-8")
        return True, f"Report generated and saved as {filename}.", report, filename

    def load_sample_data(self):
        today = datetime.now()
        samples = [
            ("Paracetamol 500mg Tablet", "PCM-201", 120, 32.0, (today + timedelta(days=340)).strftime("%Y-%m-%d")),
            ("Amoxicillin 250mg Capsule", "AMX-104", 65, 95.0, (today + timedelta(days=210)).strftime("%Y-%m-%d")),
            ("Benadryl Cough Syrup 100ml", "SYR-882", 40, 145.0, (today + timedelta(days=18)).strftime("%Y-%m-%d")),
            ("Vitamin D3 Softgel Capsule", "VIT-512", 85, 220.0, (today + timedelta(days=180)).strftime("%Y-%m-%d")),
            ("Azithromycin 500mg Tablet", "AZI-309", 50, 118.5, (today + timedelta(days=25)).strftime("%Y-%m-%d")),
            ("Digene Mint Antacid Syrup", "DIG-701", 30, 165.0, (today + timedelta(days=290)).strftime("%Y-%m-%d")),
        ]
        for name, batch, qty, mrp, exp in samples:
            self.add_medicine(name, batch, qty, mrp, exp)

        if not self.data["customers"]:
            self.add_customer("Aarav Sharma", "9876543210")
            self.add_customer("Priya Verma", "9123456789")


# =============================================================================
# 2. High-Definition Cursor-Based 3D Stage (Red & Green Medical Theme)
#    Strictly cursor-driven (zero looping video/GIF), crisp HD WebGL rendering
# =============================================================================
def render_cursor_3d_stage(medicines, height: int = 385):
    meds_json = json.dumps(medicines).replace("</", "<\\/")

    html_code = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
          overflow: hidden;
          background: radial-gradient(circle at 22% 22%, #092c1e 0%, #0a1210 55%, #24090d 100%);
          font-family: 'Segoe UI', system-ui, sans-serif;
          color: #ecfdf5;
          user-select: none;
        }}
        #stage {{
          width: 100%;
          height: {height}px;
          position: relative;
          border-radius: 16px;
          overflow: hidden;
          border: 1px solid rgba(16, 185, 129, 0.42);
          cursor: grab;
        }}
        #stage:active {{ cursor: grabbing; }}
        .hud-bar {{
          position: absolute;
          top: 12px;
          left: 14px;
          right: 14px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          pointer-events: none;
          z-index: 10;
        }}
        .pill-tag {{
          background: rgba(6, 22, 16, 0.84);
          border: 1px solid rgba(16, 185, 129, 0.55);
          padding: 6px 12px;
          border-radius: 999px;
          font-size: 12px;
          color: #a7f3d0;
          letter-spacing: 0.25px;
        }}
        .pill-tag.red {{
          border-color: rgba(239, 68, 68, 0.62);
          color: #fecaca;
          background: rgba(36, 9, 12, 0.84);
        }}
        #inspector {{
          position: absolute;
          bottom: 12px;
          left: 14px;
          right: 14px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: rgba(7, 18, 14, 0.88);
          border-left: 4px solid #10b981;
          border-right: 4px solid #ef4444;
          border-top: 1px solid rgba(255, 255, 255, 0.08);
          border-bottom: 1px solid rgba(255, 255, 255, 0.08);
          border-radius: 10px;
          padding: 9px 14px;
          font-size: 12.5px;
          pointer-events: none;
          z-index: 10;
        }}
        #inspector strong {{ color: #34d399; }}
        #inspector .red-accent {{ color: #f87171; font-weight: 600; }}
        #fallback-canvas {{
          display: none;
          width: 100%;
          height: 100%;
        }}
      </style>
      <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    </head>
    <body>
      <div id="stage">
        <div class="hud-bar">
          <div class="pill-tag">Move cursor to steer Capsule, Tablet &amp; Syrup</div>
          <div class="pill-tag red">Drag to orbit &bull; Click to spin &bull; Scroll to zoom</div>
        </div>
        <div id="inspector">
          <span id="info-main"><strong>MEDX Interactive Lab:</strong> Glide your cursor to tilt, light up, and inspect live stock models.</span>
          <span id="info-coords" class="red-accent">X: 0.00 | Y: 0.00</span>
        </div>
        <canvas id="fallback-canvas"></canvas>
      </div>

      <script>
        const MEDS = {meds_json};
        const stage = document.getElementById("stage");
        const infoMain = document.getElementById("info-main");
        const infoCoords = document.getElementById("info-coords");

        function summarizeByType(kind) {{
          const matches = MEDS.filter((m) => m.name.toLowerCase().includes(kind));
          const totalUnits = matches.reduce((acc, m) => acc + (m.quantity || 0), 0);
          if (matches.length > 0) {{
            return `<strong>${{kind.toUpperCase()}}S IN STOCK:</strong> ${{matches.length}} batch(es), ${{totalUnits}} unit(s) — e.g. ${{matches[0].name}}`;
          }}
          return `<strong>MEDX ${{kind.toUpperCase()}}:</strong> Cursor-reactive HD model (${{MEDS.length}} total batches in store)`;
        }}

        // Crisp HiDPI Canvas Fallback if offline
        function startCursorFallback() {{
          const canvas = document.getElementById("fallback-canvas");
          canvas.style.display = "block";
          const ctx = canvas.getContext("2d");
          let mx = 0, my = 0;

          function resize() {{
            const dpr = Math.min(window.devicePixelRatio || 1, 2);
            canvas.width = stage.clientWidth * dpr;
            canvas.height = stage.clientHeight * dpr;
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            draw();
          }}
          resize();
          window.addEventListener("resize", resize);

          stage.addEventListener("pointermove", (e) => {{
            const rect = stage.getBoundingClientRect();
            mx = ((e.clientX - rect.left) / rect.width) * 2 - 1;
            my = ((e.clientY - rect.top) / rect.height) * 2 - 1;
            infoCoords.textContent = `X: ${{mx.toFixed(2)}} | Y: ${{my.toFixed(2)}}`;
            draw();
          }});

          function draw() {{
            const w = stage.clientWidth, h = stage.clientHeight;
            ctx.clearRect(0, 0, w, h);
            const items = [
              {{ x: w * 0.24 + mx * 28, y: h * 0.48 + my * 20, label: "CAPSULE", c1: "#dc2626", c2: "#10b981" }},
              {{ x: w * 0.50 + mx * 34, y: h * 0.48 + my * 24, label: "TABLET", c1: "#10b981", c2: "#ecfdf5" }},
              {{ x: w * 0.76 + mx * 28, y: h * 0.48 + my * 20, label: "SYRUP", c1: "#059669", c2: "#ef4444" }}
            ];
            items.forEach((it) => {{
              const grad = ctx.createRadialGradient(it.x - 16, it.y - 16, 6, it.x, it.y, 56);
              grad.addColorStop(0, it.c2);
              grad.addColorStop(1, it.c1);
              ctx.fillStyle = grad;
              ctx.beginPath();
              ctx.arc(it.x, it.y, 46, 0, Math.PI * 2);
              ctx.fill();
              ctx.fillStyle = "#ecfdf5";
              ctx.font = "bold 12px Segoe UI";
              ctx.textAlign = "center";
              ctx.fillText(it.label, it.x, it.y + 68);
            }});
          }}
        }}

        if (typeof THREE === "undefined") {{
          startCursorFallback();
        }} else {{
          const scene = new THREE.Scene();
          const camera = new THREE.PerspectiveCamera(44, stage.clientWidth / stage.clientHeight, 0.1, 100);
          camera.position.set(0, 0.65, 7.5);

          const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true, powerPreference: "high-performance" }});
          renderer.setSize(stage.clientWidth, stage.clientHeight);
          renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
          renderer.toneMapping = THREE.ACESFilmicToneMapping;
          renderer.toneMappingExposure = 1.15;
          stage.appendChild(renderer.domElement);

          // High-clarity Studio Lighting (Emerald + Crimson + Cursor Key Light)
          scene.add(new THREE.AmbientLight(0xe2fcef, 0.6));

          const hemi = new THREE.HemisphereLight(0xa7f3d0, 0x450a0a, 0.65);
          scene.add(hemi);

          const greenLight = new THREE.PointLight(0x10b981, 2.4, 24);
          greenLight.position.set(-5.2, 4.2, 4.5);
          scene.add(greenLight);

          const redLight = new THREE.PointLight(0xef4444, 2.2, 24);
          redLight.position.set(5.2, 3.8, 4.5);
          scene.add(redLight);

          const cursorLight = new THREE.PointLight(0xffffff, 2.1, 16);
          cursorLight.position.set(0, 1.0, 5.0);
          scene.add(cursorLight);

          // Crisp Floor Grid
          const grid = new THREE.GridHelper(18, 24, 0x10b981, 0x4c141c);
          grid.position.y = -2.1;
          grid.material.opacity = 0.42;
          grid.material.transparent = true;
          scene.add(grid);

          // High-res Procedural Label Texture for the Syrup Bottle
          function makeLabelTexture() {{
            const c = document.createElement("canvas");
            c.width = 1024;
            c.height = 384;
            const g = c.getContext("2d");
            g.fillStyle = "#f8fafc";
            g.fillRect(0, 0, c.width, c.height);
            // Green top & red bottom trim stripes
            g.fillStyle = "#059669";
            g.fillRect(0, 0, c.width, 36);
            g.fillStyle = "#dc2626";
            g.fillRect(0, c.height - 36, c.width, 36);
            // Red medical cross centered on front face
            const cx = c.width * 0.5;
            g.fillStyle = "#dc2626";
            g.fillRect(cx - 55, 118, 110, 34);
            g.fillRect(cx - 17, 80, 34, 110);
            // Sharp typography
            g.fillStyle = "#064e3b";
            g.font = "bold 54px Segoe UI, sans-serif";
            g.textAlign = "center";
            g.fillText("MEDX SYRUP", cx, 278);
            g.fillStyle = "#dc2626";
            g.font = "600 24px Segoe UI, sans-serif";
            g.fillText("CLINICAL FORMULA  •  100 ML", cx, 318);

            const tex = new THREE.CanvasTexture(c);
            tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
            return tex;
          }}

          const interactiveGroups = [];

          // Glossy Physical Materials (Ultra-Clear Highlights)
          const redGloss = new THREE.MeshPhysicalMaterial({{
            color: 0xdc2626, roughness: 0.14, metalness: 0.08, clearcoat: 1.0, clearcoatRoughness: 0.08
          }});
          const greenGloss = new THREE.MeshPhysicalMaterial({{
            color: 0x10b981, roughness: 0.14, metalness: 0.08, clearcoat: 1.0, clearcoatRoughness: 0.08
          }});
          const pearlMat = new THREE.MeshPhysicalMaterial({{
            color: 0xf8fafc, roughness: 0.18, metalness: 0.05, clearcoat: 0.85, clearcoatRoughness: 0.12
          }});

          // ---- 1. HD Glossy Red & Green Capsule (Left) ----
          const capsuleGroup = new THREE.Group();
          const capCylTop = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.56, 0.86, 64), redGloss);
          capCylTop.position.y = 0.43;
          const capDomeTop = new THREE.Mesh(new THREE.SphereGeometry(0.56, 64, 32, 0, Math.PI * 2, 0, Math.PI / 2), redGloss);
          capDomeTop.position.y = 0.86;

          const capCylBot = new THREE.Mesh(new THREE.CylinderGeometry(0.545, 0.545, 0.86, 64), greenGloss);
          capCylBot.position.y = -0.43;
          const capDomeBot = new THREE.Mesh(new THREE.SphereGeometry(0.545, 64, 32, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), greenGloss);
          capDomeBot.position.y = -0.86;

          const seamRing = new THREE.Mesh(new THREE.TorusGeometry(0.562, 0.022, 24, 64), pearlMat);
          seamRing.rotation.x = Math.PI / 2;

          capsuleGroup.add(capCylTop, capDomeTop, capCylBot, capDomeBot, seamRing);
          capsuleGroup.position.set(-2.75, 0.05, 0);
          capsuleGroup.rotation.z = -0.35;
          capsuleGroup.userData = {{ kind: "capsule", baseX: -2.75, baseY: 0.05, baseRotZ: -0.35, spinBoost: 0 }};
          scene.add(capsuleGroup);
          interactiveGroups.push(capsuleGroup);

          // ---- 2. HD Emerald-Rimmed Tablet with Red Cross (Center) ----
          const tabletGroup = new THREE.Group();
          const tabBody = new THREE.Mesh(new THREE.CylinderGeometry(1.06, 1.06, 0.34, 64), pearlMat);
          tabBody.rotation.x = Math.PI / 2;

          const tabRim = new THREE.Mesh(new THREE.TorusGeometry(1.05, 0.135, 28, 64), greenGloss);
          const crossH = new THREE.Mesh(new THREE.BoxGeometry(0.86, 0.22, 0.40), redGloss);
          const crossV = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.86, 0.40), redGloss);

          tabletGroup.add(tabBody, tabRim, crossH, crossV);
          tabletGroup.position.set(0, 0.05, 0.22);
          tabletGroup.userData = {{ kind: "tablet", baseX: 0, baseY: 0.05, baseRotZ: 0, spinBoost: 0 }};
          scene.add(tabletGroup);
          interactiveGroups.push(tabletGroup);

          // ---- 3. HD Emerald Glass Syrup Bottle with Red Cap (Right) ----
          const syrupGroup = new THREE.Group();
          const glassMat = new THREE.MeshPhysicalMaterial({{
            color: 0x059669, roughness: 0.08, metalness: 0.1, clearcoat: 1.0,
            clearcoatRoughness: 0.05, transparent: true, opacity: 0.92
          }});
          const bottleBody = new THREE.Mesh(new THREE.CylinderGeometry(0.76, 0.74, 1.66, 64), glassMat);
          bottleBody.position.y = -0.32;

          const shoulder = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.76, 0.44, 64), glassMat);
          shoulder.position.y = 0.72;

          const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.34, 0.34, 48), glassMat);
          neck.position.y = 1.09;

          const redCap = new THREE.Mesh(new THREE.CylinderGeometry(0.41, 0.41, 0.38, 48), redGloss);
          redCap.position.y = 1.43;

          const dosingRing = new THREE.Mesh(new THREE.TorusGeometry(0.41, 0.028, 20, 48), pearlMat);
          dosingRing.rotation.x = Math.PI / 2;
          dosingRing.position.y = 1.24;

          const label = new THREE.Mesh(
            new THREE.CylinderGeometry(0.772, 0.762, 0.90, 64, 1, true),
            new THREE.MeshStandardMaterial({{ map: makeLabelTexture(), roughness: 0.38, metalness: 0.05 }})
          );
          label.position.y = -0.30;
          label.rotation.y = -Math.PI / 2;

          syrupGroup.add(bottleBody, shoulder, neck, redCap, dosingRing, label);
          syrupGroup.position.set(2.75, -0.15, 0);
          syrupGroup.userData = {{ kind: "syrup", baseX: 2.75, baseY: -0.15, baseRotZ: 0, spinBoost: 0 }};
          scene.add(syrupGroup);
          interactiveGroups.push(syrupGroup);

          // Strictly Cursor-Driven Interaction State
          let targetCursorX = 0;
          let targetCursorY = 0;
          let smoothX = 0;
          let smoothY = 0;
          let orbitYaw = 0;
          let orbitPitch = 0;
          let zoomZ = 7.5;
          let dragging = false;
          let lastPx = 0;
          let lastPy = 0;
          let hoveredGroup = null;

          const raycaster = new THREE.Raycaster();
          const pointerNDC = new THREE.Vector2();
          const dom = renderer.domElement;

          dom.addEventListener("pointermove", (e) => {{
            const rect = dom.getBoundingClientRect();
            const nx = ((e.clientX - rect.left) / rect.width) * 2 - 1;
            const ny = -(((e.clientY - rect.top) / rect.height) * 2 - 1);
            targetCursorX = nx;
            targetCursorY = ny;
            pointerNDC.set(nx, ny);
            infoCoords.textContent = `X: ${{nx.toFixed(2)}} | Y: ${{ny.toFixed(2)}}`;

            if (dragging) {{
              orbitYaw += (e.clientX - lastPx) * 0.008;
              orbitPitch = Math.max(-0.65, Math.min(0.65, orbitPitch + (e.clientY - lastPy) * 0.006));
              lastPx = e.clientX;
              lastPy = e.clientY;
            }}

            raycaster.setFromCamera(pointerNDC, camera);
            const hits = raycaster.intersectObjects(interactiveGroups, true);
            if (hits.length > 0) {{
              let root = hits[0].object;
              while (root.parent && root.parent !== scene) root = root.parent;
              if (hoveredGroup !== root) {{
                hoveredGroup = root;
                infoMain.innerHTML = summarizeByType(root.userData.kind);
              }}
              dom.style.cursor = dragging ? "grabbing" : "pointer";
            }} else {{
              hoveredGroup = null;
              dom.style.cursor = dragging ? "grabbing" : "grab";
            }}
          }});

          dom.addEventListener("pointerdown", (e) => {{
            dragging = true;
            lastPx = e.clientX;
            lastPy = e.clientY;
          }});
          window.addEventListener("pointerup", () => {{ dragging = false; }});

          dom.addEventListener("click", () => {{
            if (hoveredGroup) {{
              hoveredGroup.userData.spinBoost += Math.PI * 2;
              infoMain.innerHTML = summarizeByType(hoveredGroup.userData.kind);
            }}
          }});

          dom.addEventListener("wheel", (e) => {{
            e.preventDefault();
            zoomZ = Math.max(4.6, Math.min(11.5, zoomZ + e.deltaY * 0.004));
          }}, {{ passive: false }});

          function renderFrame() {{
            requestAnimationFrame(renderFrame);

            smoothX += (targetCursorX - smoothX) * 0.11;
            smoothY += (targetCursorY - smoothY) * 0.11;

            const totalYaw = orbitYaw + smoothX * 0.28;
            const totalPitch = orbitPitch - smoothY * 0.18;
            camera.position.x = Math.sin(totalYaw) * zoomZ;
            camera.position.y = 0.65 + Math.sin(totalPitch) * 3.4;
            camera.position.z = Math.cos(totalYaw) * zoomZ;
            camera.lookAt(0, 0, 0);

            cursorLight.position.set(smoothX * 5.2, smoothY * 3.0 + 0.8, 4.4);

            interactiveGroups.forEach((grp) => {{
              const isHovered = grp === hoveredGroup;
              const targetScale = isHovered ? 1.14 : 1.0;
              grp.scale.x += (targetScale - grp.scale.x) * 0.14;
              grp.scale.y += (targetScale - grp.scale.y) * 0.14;
              grp.scale.z += (targetScale - grp.scale.z) * 0.14;

              const spinStep = grp.userData.spinBoost * 0.12;
              grp.userData.spinBoost -= spinStep;

              const targetRotY = smoothX * 1.15 + orbitYaw * 0.4;
              const targetRotX = -smoothY * 0.75;
              grp.rotation.y += (targetRotY - grp.rotation.y) * 0.12 + spinStep;
              grp.rotation.x += (targetRotX - grp.rotation.x) * 0.12;
              grp.rotation.z = grp.userData.baseRotZ - smoothX * 0.18;

              const targetY = grp.userData.baseY + smoothY * 0.25 + (isHovered ? 0.22 : 0);
              grp.position.y += (targetY - grp.position.y) * 0.12;
            }});

            renderer.render(scene, camera);
          }}
          renderFrame();

          window.addEventListener("resize", () => {{
            camera.aspect = stage.clientWidth / stage.clientHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(stage.clientWidth, stage.clientHeight);
          }});
        }}
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=height + 10)


# =============================================================================
# 3. Red & Green Clinical Theme Styling
# =============================================================================
def inject_red_green_theme():
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(155deg, #07140f 0%, #0d1914 55%, #19090c 100%);
            color: #ecfdf5;
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #091d15 0%, #14090c 100%);
            border-right: 1px solid rgba(16, 185, 129, 0.28);
        }
        h1, h2 {
            color: #34d399 !important;
        }
        h3, h4 {
            color: #f87171 !important;
        }
        div[data-testid="stMetric"] {
            background: linear-gradient(135deg, rgba(10, 34, 24, 0.92), rgba(32, 10, 14, 0.85));
            border: 1px solid rgba(16, 185, 129, 0.35);
            border-left: 4px solid #ef4444;
            border-radius: 12px;
            padding: 12px 14px;
        }
        div[data-testid="stMetric"] label {
            color: #a7f3d0 !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #059669, #dc2626);
            color: #ffffff;
            border: none;
            font-weight: 600;
        }
        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(90deg, #10b981, #ef4444);
        }
        .pulse-card {
            background: rgba(8, 24, 18, 0.88);
            border: 1px solid rgba(16, 185, 129, 0.42);
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 12px;
        }
        .pulse-card.alert {
            background: rgba(36, 10, 14, 0.88);
            border: 1px solid rgba(239, 68, 68, 0.52);
        }
        .pulse-title {
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            color: #6ee7b7;
            margin-bottom: 4px;
        }
        .pulse-card.alert .pulse-title {
            color: #fca5a5;
        }
        .pulse-val {
            font-size: 1.55rem;
            font-weight: 700;
            color: #ffffff;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _medicine_status(med: dict) -> str:
    today = datetime.now()
    exp_dt = Medical.parse_expiry(med["expiry"])
    if exp_dt <= today:
        return "🔴 Expired"
    if med["quantity"] <= 0:
        return "🔴 Out of Stock"
    if exp_dt <= today + timedelta(days=30):
        return "🟠 Near Expiry (<=30d)"
    return "🟢 In Stock"


# =============================================================================
# 4. MEDX — Sidebar-Driven Pharmacy Console (All 12 CLI Features)
# =============================================================================
def main():
    st.set_page_config(
        page_title="MEDX — Smart Pharmacy",
        page_icon="🩺",
        layout="wide",
    )
    inject_red_green_theme()

    med_store = Medical()
    medicines = med_store.data["medicines"]
    customers = med_store.data["customers"]
    expired_list = med_store.get_expired_medicines()
    near_list = med_store.get_near_expired_medicines(30)
    total_units = sum(m["quantity"] for m in medicines)

    # Sidebar Navigation Rail (distinct from Library horizontal-tab layout)
    with st.sidebar:
        st.title("🩺 MEDX")
        st.caption("Smart Pharmacy Console")
        st.divider()

        page = st.radio(
            "Workspace",
            [
                "🏥 Counter & POS",
                "📦 Inventory",
                "➕ Add / Restock / Delete",
                "⚠️ Expiry Watch",
                "👥 Customer Hub",
            ],
        )

        st.divider()
        st.caption(f"Database: `medical.json` | {len(medicines)} batches")
        if st.button("Load Sample Pharmacy Data", use_container_width=True):
            med_store.load_sample_data()
            st.toast("Sample medicines & customers loaded!", icon="🩺")
            st.rerun()

    # =========================================================================
    # PAGE 1: Counter & POS (Split HD Cursor Stage + Live Pulse + Quick Sell)
    # =========================================================================
    if page == "🏥 Counter & POS":
        st.title("🩺 MEDX")

        col_stage, col_pulse = st.columns([2.15, 1])
        with col_stage:
            render_cursor_3d_stage(medicines, height=375)
        with col_pulse:
            st.markdown(
                f"""
                <div class="pulse-card">
                  <div class="pulse-title">🟢 Active Stock Units</div>
                  <div class="pulse-val">{total_units} units <span style="font-size:0.9rem;color:#6ee7b7;">({len(medicines)} batches)</span></div>
                </div>
                <div class="pulse-card alert">
                  <div class="pulse-title">🔴 Expiry Alerts</div>
                  <div class="pulse-val">{len(expired_list)} expired &bull; {len(near_list)} near</div>
                </div>
                <div class="pulse-card">
                  <div class="pulse-title">🟢 Registered Customers</div>
                  <div class="pulse-val">{len(customers)} profiles</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()
        st.subheader("🧾 Dispense & Bill (Nearest Expiry First)")

        sell_filter = st.text_input(
            "Quick filter sellable medicine",
            placeholder="Type medicine name (e.g., Paracetamol, Syrup, Capsule)...",
        )
        sellable = med_store.get_sellable_medicines(sell_filter)

        if not sellable:
            st.warning("No sellable stock found (out of stock or expired).")
        else:
            batch_options = {
                f"{m['name']} | Batch {m['batch']} ({m['id']}) | Qty: {m['quantity']} | MRP: {m['mrp']:.2f} | Exp: {m['expiry']}": m
                for m in sellable
            }
            chosen_label = st.selectbox("Select Batch to Dispense", list(batch_options.keys()))
            chosen_med = batch_options[chosen_label]

            s1, s2, s3 = st.columns(3)
            with s1:
                sell_qty = st.number_input(
                    "Quantity to Sell",
                    min_value=1,
                    max_value=int(chosen_med["quantity"]),
                    value=1,
                    step=1,
                )
            with s2:
                discount_pct = st.number_input(
                    "Discount % (0 to 20)",
                    min_value=0.0,
                    max_value=20.0,
                    value=0.0,
                    step=0.5,
                )
            with s3:
                cust_choices = ["Walk-in (Skip Customer)"] + [
                    f"{c['name']} ({c['phone']})" for c in customers
                ]
                selected_cust = st.selectbox("Customer (Optional)", cust_choices)
                cust_phone = (
                    ""
                    if selected_cust == "Walk-in (Skip Customer)"
                    else selected_cust.split("(")[-1].rstrip(")")
                )

            est_total = sell_qty * chosen_med["mrp"] * (1 - discount_pct / 100.0)
            b1, b2 = st.columns([1, 2])
            b1.metric("Payable Total", f"{est_total:.2f}")
            with b2:
                st.write("")
                if st.button("Complete Sale & Print Bill", type="primary", use_container_width=True):
                    ok, msg, bill_text = med_store.sell_medicine(
                        med_id=chosen_med["id"],
                        qty=int(sell_qty),
                        discount=float(discount_pct),
                        cust_phone=cust_phone,
                    )
                    if ok:
                        st.session_state["last_bill"] = bill_text
                        st.toast(msg, icon="🧾")
                        st.rerun()
                    else:
                        st.error(msg)

        if st.session_state.get("last_bill"):
            with st.container(border=True):
                st.markdown("**Latest Pharmacy Bill**")
                st.code(st.session_state["last_bill"], language="text")
                st.download_button(
                    "Download Bill (.txt)",
                    data=st.session_state["last_bill"],
                    file_name=f"bill_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                )

    # =========================================================================
    # PAGE 2: Inventory & Search (Options 2 & 3)
    # =========================================================================
    elif page == "📦 Inventory":
        st.title("📦 MEDX Inventory")
        search_kw = st.text_input(
            "Search by Medicine Name, Batch, or ID",
            placeholder="Results are automatically sorted by nearest expiry first...",
        )
        results = med_store.search_medicines(search_kw)

        if not results:
            st.info(
                "No medicine stock found. Add medicines from **Add / Restock / Delete** "
                "or click **Load Sample Pharmacy Data** in the sidebar."
            )
        else:
            st.dataframe(
                [
                    {
                        "ID": m["id"],
                        "Name": m["name"],
                        "Batch": m["batch"],
                        "Quantity": m["quantity"],
                        "MRP": f"{m['mrp']:.2f}",
                        "Expiry": m["expiry"],
                        "Status": _medicine_status(m),
                    }
                    for m in results
                ],
                use_container_width=True,
                hide_index=True,
            )

    # =========================================================================
    # PAGE 3: Add Medicine, Update Stock & Delete Batch (Options 1, 7 & 8)
    # =========================================================================
    elif page == "➕ Add / Restock / Delete":
        st.title("➕ MEDX Stock Control")

        col_add, col_ops = st.columns([1.2, 1])
        with col_add:
            st.subheader("Add New Medicine")
            with st.form("add_med_form", clear_on_submit=True):
                med_name = st.text_input("Medicine Name", placeholder="e.g., Amoxicillin 250mg Capsule")
                med_batch = st.text_input("Batch No", placeholder="e.g., AMX-104")
                c1, c2 = st.columns(2)
                med_qty = c1.number_input("Quantity", min_value=1, value=20, step=1)
                med_mrp = c2.number_input("MRP", min_value=0.01, value=75.0, step=1.0, format="%.2f")
                med_expiry = st.date_input(
                    "Expiry Date",
                    value=datetime.now().date() + timedelta(days=180),
                )
                update_mrp = st.checkbox(
                    "If this batch already exists with a different MRP, update to the new MRP",
                    value=False,
                )
                if st.form_submit_button("Add Medicine", type="primary", use_container_width=True):
                    ok, msg = med_store.add_medicine(
                        name=med_name,
                        batch=med_batch,
                        quantity=int(med_qty),
                        mrp=float(med_mrp),
                        expiry=med_expiry.strftime("%Y-%m-%d"),
                        update_mrp_if_exists=update_mrp,
                    )
                    if ok:
                        st.toast(msg, icon="✅")
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        with col_ops:
            st.subheader("Update Existing Stock")
            if not medicines:
                st.info("No medicines available to restock.")
            else:
                upd_map = {
                    f"{m['name']} | Batch {m['batch']} ({m['id']}) — Qty: {m['quantity']}": m
                    for m in medicines
                }
                upd_med = upd_map[st.selectbox("Batch to Restock", list(upd_map.keys()))]
                with st.form("restock_form"):
                    add_qty = st.number_input("Quantity to Add", min_value=1, value=10, step=1)
                    change_mrp = st.checkbox("Update MRP?")
                    new_mrp_val = st.number_input(
                        "New MRP",
                        min_value=0.01,
                        value=float(upd_med["mrp"]),
                        step=1.0,
                        format="%.2f",
                    )
                    if st.form_submit_button("Update Stock", type="primary", use_container_width=True):
                        ok, msg = med_store.update_stock(
                            upd_med["id"],
                            int(add_qty),
                            new_mrp=float(new_mrp_val) if change_mrp else None,
                        )
                        if ok:
                            st.toast(msg, icon="📦")
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

            st.divider()
            st.subheader("Delete Medicine Batch")
            if not medicines:
                st.info("No medicines available to delete.")
            else:
                del_map = {
                    f"{m['name']} | Batch {m['batch']} ({m['id']}) — Exp: {m['expiry']}": m
                    for m in medicines
                }
                del_med = del_map[st.selectbox("Batch to Delete", list(del_map.keys()))]
                confirm_del = st.checkbox(
                    f"Confirm deleting {del_med['name']} (Batch {del_med['batch']})"
                )
                if st.button(
                    "Delete Batch",
                    type="secondary",
                    disabled=not confirm_del,
                    use_container_width=True,
                ):
                    ok, msg = med_store.delete_medicine(del_med["id"])
                    if ok:
                        st.toast(msg, icon="🗑️")
                        st.rerun()
                    else:
                        st.error(msg)

    # =========================================================================
    # PAGE 4: Expiry Watch (Options 5 & 6)
    # =========================================================================
    elif page == "⚠️ Expiry Watch":
        st.title("⚠️ MEDX Expiry Watch")
        c_exp, c_near = st.columns(2)
        with c_exp:
            st.subheader("🔴 Expired Medicines")
            if not expired_list:
                st.success("No expired medicines in stock.")
            else:
                st.dataframe(
                    [
                        {
                            "ID": m["id"],
                            "Name": m["name"],
                            "Batch": m["batch"],
                            "Qty": m["quantity"],
                            "MRP": f"{m['mrp']:.2f}",
                            "Expiry": m["expiry"],
                        }
                        for m in expired_list
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

        with c_near:
            st.subheader("🟠 Near-Expiry (Next 30 Days)")
            if not near_list:
                st.info("No medicines expiring in the next 30 days.")
            else:
                st.dataframe(
                    [
                        {
                            "ID": m["id"],
                            "Name": m["name"],
                            "Batch": m["batch"],
                            "Qty": m["quantity"],
                            "MRP": f"{m['mrp']:.2f}",
                            "Expiry": m["expiry"],
                        }
                        for m in near_list
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

    # =========================================================================
    # PAGE 5: Customer Hub (Options 9, 10, 11 & 12)
    # =========================================================================
    elif page == "👥 Customer Hub":
        st.title("👥 MEDX Customer Hub")

        col_new, col_dir = st.columns([1, 1.8])
        with col_new:
            st.subheader("Register Customer")
            with st.form("add_cust_form", clear_on_submit=True):
                c_name = st.text_input("Customer Name", placeholder="Full name")
                c_phone = st.text_input("Phone Number", placeholder="Digits only")
                if st.form_submit_button("Add Customer", type="primary", use_container_width=True):
                    ok, msg = med_store.add_customer(c_name, c_phone)
                    if ok:
                        st.toast(msg, icon="👤")
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        with col_dir:
            st.subheader("Customer Directory")
            if not customers:
                st.info("No customers registered yet.")
            else:
                st.dataframe(
                    [
                        {
                            "ID": c["id"],
                            "Name": c["name"],
                            "Phone": c["phone"],
                            "Purchases": len(c["purchases"]),
                        }
                        for c in customers
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

        st.divider()
        st.subheader("View Customer Record & Export Purchase Report")
        if customers:
            cust_map = {
                f"{c['name']} ({c['phone']}) — {c['id']}": c["phone"]
                for c in customers
            }
            chosen_phone = cust_map[
                st.selectbox("Select Customer", list(cust_map.keys()))
            ]
            customer = med_store.get_customer_by_phone(chosen_phone)
            if customer:
                k1, k2, k3 = st.columns(3)
                k1.metric("Customer ID", customer["id"])
                k2.metric("Total Purchases", len(customer["purchases"]))
                k3.metric(
                    "Total Spent",
                    f"{sum(p['Paid'] for p in customer['purchases']):.2f}",
                )

                if customer["purchases"]:
                    st.dataframe(
                        customer["purchases"],
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info("No purchases recorded yet for this customer.")

                ok, _, report_text, filename = med_store.build_customer_report(
                    chosen_phone, save_file=False
                )
                if ok and report_text:
                    b_save, b_dl = st.columns(2)
                    with b_save:
                        if st.button(f"Save {filename} to Disk", use_container_width=True):
                            ok_s, msg_s, _, _ = med_store.build_customer_report(
                                chosen_phone, save_file=True
                            )
                            if ok_s:
                                st.toast(msg_s, icon="📄")
                                st.success(msg_s)
                    with b_dl:
                        st.download_button(
                            f"Download {filename}",
                            data=report_text,
                            file_name=filename,
                            mime="text/plain",
                            use_container_width=True,
                        )
                    with st.expander("Preview Customer Report"):
                        st.code(report_text, language="text")


if __name__ == "__main__":
    main()
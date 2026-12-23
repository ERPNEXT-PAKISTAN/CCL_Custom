import frappe


def sync_attendance_device(doc, method=None):
	device_id = (doc.device_id or "").strip()
	if not device_id or frappe.db.exists("Attendance Device", device_id):
		return

	frappe.get_doc({"doctype": "Attendance Device", "device_id": device_id}).insert(ignore_permissions=True)

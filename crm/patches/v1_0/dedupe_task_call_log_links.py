import frappe


def execute():
	"""A task should belong to at most one call log, but that rule was only enforced
	going forward once `_unlink_task_from_other_call_logs` shipped. Clean up any task
	that was already linked to more than one call log before then, keeping the link
	that was created first (the call the task actually originated from)."""
	duplicate_tasks = frappe.db.sql(
		"""
		SELECT link_name
		FROM `tabDynamic Link`
		WHERE parenttype = 'CRM Call Log'
			AND link_doctype = 'CRM Task'
		GROUP BY link_name
		HAVING COUNT(*) > 1
		""",
		as_dict=True,
	)

	for row in duplicate_tasks:
		links = frappe.db.get_all(
			"Dynamic Link",
			filters={
				"parenttype": "CRM Call Log",
				"link_doctype": "CRM Task",
				"link_name": row.link_name,
			},
			fields=["name"],
			order_by="creation asc",
		)
		for link in links[1:]:
			frappe.db.delete("Dynamic Link", {"name": link.name})

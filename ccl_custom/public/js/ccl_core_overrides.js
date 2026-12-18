/* Keep company-specific Desk behavior in CCL Customizations instead of Frappe core. */
(() => {
	function install_sidebar_override() {
		const prototype = frappe.ui?.Sidebar?.prototype;
		if (!prototype || prototype._ccl_shell_route_override) return !!prototype;
		const original = prototype.shell_for_route;
		if (typeof original !== "function") return false;

		prototype.shell_for_route = function (route) {
			const stated = this.shell_from_url(route);
			if (stated) return stated;

			const entity = this.entity_from_route(route);
			const kind = this.link_type_from_route(route);
			const owner = entity && frappe.boot.entity_module?.[entity];
			if (
				owner &&
				owner !== this.current_module &&
				frappe.boot.module_sidebars?.[owner] &&
				this.get_modules_linking(entity, kind).includes(owner)
			) {
				return owner;
			}
			return original.call(this, route);
		};
		prototype._ccl_shell_route_override = true;
		return true;
	}

	function install_page_cache_override() {
		const pageview = frappe.views?.pageview;
		if (!pageview) return false;
		if (typeof pageview.with_page !== "function") return false;
		if (pageview._ccl_page_cache_override) return true;
		const original = pageview.with_page;
		pageview.with_page = function (name, callback) {
			if (name === "sales-vs-expenses") {
				localStorage.removeItem("_page:" + name);
				if (locals.Page) delete locals.Page[name];
			}
			return original.call(this, name, callback);
		};
		pageview._ccl_page_cache_override = true;
		return true;
	}

	let attempts = 0;
	function install() {
		const sidebar_ready = install_sidebar_override();
		const pageview_ready = install_page_cache_override();
		if ((!sidebar_ready || !pageview_ready) && attempts++ < 50) {
			window.setTimeout(install, 100);
		}
	}
	install();
})();

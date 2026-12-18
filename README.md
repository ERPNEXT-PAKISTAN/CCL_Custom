### CCL Customizations

CCL Customizations for shared ERPNext custom features across companies.

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench install-app ccl_custom
```

### Sales Price Visibility

The app adds a **Can View Sales Prices** checkbox to User. It controls the
`CCL Sales Price Viewer` role, which grants field-level access to rates,
discounts, tax details, and totals on Sales Orders and Delivery Notes. Clear the
checkbox on a User to hide those fields; select it to allow access. Existing
active system users keep their current access during initial setup, except
`zeeshansadiq1280@gmail.com`, whose access starts disabled.

Review custom Query Reports, database reports, and print formats separately;
custom SQL and templates may need their own access restrictions.

Number Cards that aggregate a protected field show no value to users without
price access, avoiding a permission error without exposing the total.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/ccl_custom
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit

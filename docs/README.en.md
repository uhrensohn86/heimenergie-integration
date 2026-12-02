# HeimEnergie – English quick start

[Deutsch](../README.md)

HeimEnergie is a local energy monitoring project for Home Assistant. It separates metering hardware from the appliances being measured. No household electricity meter is required for individual device monitoring. The software is in alpha; available release versions may differ from the main branch.

## Integration

Install the integration via Marketplace (or HACS on older installations), restart Home Assistant if required, and add HeimEnergie under Settings → Devices & services. Select metering devices, assign appliances, and configure the tariff and monthly standing charge. Suitable sensors are reused and missing period sensors are supplied where possible. TermuMeter is optional and its household meter history support is experimental.

New period sensors do not automatically reconstruct past readings. Historical tariff changes are not fully accounted for. A true appliance change requires an explicit new measurement assignment; renaming alone preserves the existing identity.

Create a backup before updating. For support, report version numbers and anonymised reproduction steps via GitHub Issues. Do not share personal meter data or credentials. See [privacy](../PRIVACY.md) and [MIT license](../LICENSE). The detailed documentation is currently in German.

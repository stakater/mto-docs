# Changelog

## v1.11.x

### Migration Guide

Follow these steps to upgrade to version 1.11.x from 1.10.x

- For OpenShift: update the channel from `release-1.10` to `release-1.11` in your OLM Subscription. MTO 1.11.2 requires `mto-dependencies-operator` v0.1.17 or later (v0.1.16 for 1.11.0 and 1.11.1); OLM upgrades it from the same catalog as part of the install plan.
- For Kubernetes: update the Helm chart version to `1.11.x`. The 1.11.2 chart pulls in `mto-dependencies-operator` 0.1.17.

### v1.11.2

_**December 22, 2026**_

#### Enhancements

- FinOps upgraded to [v0.2.1](https://docs.stakater.com/finops-docs/release-notes/), with the FinOps gateway at v0.1.11.
- OpenCost now runs on Stakater's hardened image, `ghcr.io/stakater/ubi/opencost`.

#### Bug Fixes

- Spot CPU and RAM rates now reach the FinOps price book. Before, both the defaults and any custom `spotCPU` or `spotRAM` set in the [IntegrationConfig](concepts/integration-config.md) were silently dropped, so spot nodes were priced without them.
- Go is bumped to 1.26.12, `golang.org/x/net` to v0.64.0 and `go.opentelemetry.io/otel/sdk` to v1.47.0 to resolve known vulnerabilities.

!!! note "Behavior changes"
    - OpenCost no longer copies every node label into each cost allocation, which cuts FinOps database growth sharply on clusters with many node labels. Prices are unchanged, but cost data can no longer be filtered or grouped by a node label key. To keep that, set `ALLOCATION_NODE_LABELS_ENABLED: "true"` in the OpenCost exporter's `extraEnv` under `components.opencost.values`.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.11.2             | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.253             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.173             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.2.1              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.11             | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.1.17           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.7              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.8              | `ghcr.io/stakater/public/template-operator`               |
| `template-operator-v2`    | v0.0.8              | `ghcr.io/stakater/public/template-operator-v2`            |
| `hibernation-operator`    | v0.1.104            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.7              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `ghcr.io/stakater/public/mto/kube-state-metrics`          |
| `opencost`                | v1.121.5-11         | `ghcr.io/stakater/ubi/opencost`                           |

### v1.11.1

_**November 19, 2026**_

#### Bug Fixes

- A `{{ TENANT.USERNAME }}` placeholder in a Tenant's sandbox labels or annotations (`spec.namespaces.metadata.sandbox`) now resolves to each user's own name. Before, the first user's name was used for every sandbox and was written back into the Tenant spec, replacing the placeholder. If you were affected, restore the placeholder in your Tenant spec after upgrading.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.11.1             | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.253             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.173             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.2.0              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.7              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.1.16           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.7              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.8              | `ghcr.io/stakater/public/template-operator`               |
| `template-operator-v2`    | v0.0.8              | `ghcr.io/stakater/public/template-operator-v2`            |
| `hibernation-operator`    | v0.1.104            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.7              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `ghcr.io/stakater/public/mto/kube-state-metrics`          |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

### v1.11.0

_**October 27, 2026**_

#### Enhancements

- FinOps upgraded to [v0.2.0](https://docs.stakater.com/finops-docs/release-notes/).
- `kube-state-metrics` is now pulled from `ghcr.io/stakater/public/mto/kube-state-metrics`, a mirror of the upstream image, so showback works on clusters that cannot reach `registry.k8s.io`.

#### Bug Fixes

- The FinOps operator and Dex config operator no longer fail to install with `invalid ownership metadata ... "meta.helm.sh/release-namespace" must equal "multi-tenant-operator"` when `mto-dependencies-operator` runs in a different namespace than MTO, which is the default on OpenShift. `mto-dependencies-operator` v0.1.16 keeps the CRDs of its vendored charts current itself instead of handing them to Helm, and brings them up to date on each upgrade. Existing custom resources under those CRDs are preserved.

#### Deprecations

The built-in ways of integrating ArgoCD and Vault are **deprecated** and will be removed in a future release — both the `spec.integrations` configuration in the `IntegrationConfig` and the `Extensions` resource. Each now has a replacement that renders through Template Operator v2:

| Deprecated | Replacement |
|:---|:---|
| ArgoCD — the `IntegrationConfig` integration or the `Extensions` resource | [ArgoCD v2](extensions/argocd-v2/overview.md) |
| Vault — the `IntegrationConfig` integration | [Vault Enterprise](extensions/vault-enterprise/overview.md) |

For any other tool, [build your own extension](extensions/build-your-own/overview.md). Start migrating now, and reach out to Stakater support if you need help.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.11.0             | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.253             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.173             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.2.0              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.7              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.1.16           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.7              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.8              | `ghcr.io/stakater/public/template-operator`               |
| `template-operator-v2`    | v0.0.8              | `ghcr.io/stakater/public/template-operator-v2`            |
| `hibernation-operator`    | v0.1.104            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.7              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `ghcr.io/stakater/public/mto/kube-state-metrics`          |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

## v1.10.x

### Migration Guide

Follow these steps to upgrade to version 1.10.x from 1.9.x

- For OpenShift: update the channel from `release-1.9` to `release-1.10` in your OLM Subscription.
- For Kubernetes: update the Helm chart version to `1.10.x`.

### v1.10.2

_**October 20, 2026**_

#### Enhancements

- Tenant and Quota can now be applied in any order, so GitOps tools can sync both in one pass. A Tenant whose Quota does not exist yet is admitted with a warning instead of being rejected, and it reconciles once the Quota exists and is ready.
- Quota status now reports readiness. `kubectl get quota` shows a `READY` column, and the `Ready` condition turns `False` when the Quota's ResourceQuotas or webhook config fail to sync.
- Tenant status has a new `Provisioned` condition, shown as a `PROVISIONED` column in `kubectl get tenant`. It is `True` once the tenant's quota is enforced and its namespaces, RBAC and ClusterResourceQuota are in place. `Ready` still covers everything, including Vault and other integrations, so a tenant can be `Provisioned` but not `Ready`.
- The gateway can now trust a private CA. Set `components.gateway.values.trustedCA` in the [IntegrationConfig](concepts/integration-config.md) to a ConfigMap in the operator namespace holding a PEM bundle (key `ca-bundle.crt` by default). The bundle replaces the image's trust store, so it must include every CA the gateway needs, not just the private one. The gateway restarts when the bundle changes, and the operator reports an error instead of rolling out a stuck pod when the ConfigMap or key is missing.
- The gateway's JWKS fetch location can be overridden with `components.gateway.values.jwksBaseURL`. Include Dex's issuer path; `/keys` is appended. Tokens are still validated against the issuer.

#### Bug Fixes

- The gateway now fetches signing keys from a managed Dex over its in-cluster Service instead of the Dex ingress, so it no longer fails when the ingress serves a certificate the gateway does not trust.
- The `mto-custom-catalog` Helm chart no longer renders an empty `config.env` in the Subscription when no image overrides are set.
- Go is bumped to 1.26.9 and `golang.org/x/net` to v0.60.0 to resolve known vulnerabilities.

!!! note "Behavior changes"
    - A tenant does not reconcile while its Quota is missing or not ready. Its namespaces keep running, but LimitRanges and RoleBindings are not synced and new namespaces cannot join the tenant until the Quota is ready. Check `kubectl get quota` after upgrading.
    - Changing `spec.quota` on an existing tenant to a Quota that is missing or not ready is rejected. Edits that leave `spec.quota` unchanged are always accepted, even when the current Quota is unhealthy.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.10.2             | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.252             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.172             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.7              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.6              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.14           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.7              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.8              | `ghcr.io/stakater/public/template-operator`               |
| `template-operator-v2`    | v0.0.8              | `ghcr.io/stakater/public/template-operator-v2`            |
| `hibernation-operator`    | v0.1.104            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

### v1.10.1

_**September 25, 2026**_

#### Enhancements

- The showback Prometheus now scrapes only the metrics OpenCost uses. This cuts ingestion from roughly 21GB/day to 3GB/day on large clusters, where the TSDB volume could previously fill up and deadlock Prometheus. The `kubernetes-apiservers` job is removed, cAdvisor is limited to the container metrics OpenCost queries, and the annotation-driven jobs keep only kube-state-metrics and DCGM GPU metrics, so a tenant's annotated exporter can no longer fill the volume.
- The Prometheus scrape config now ships as chart `serverFiles` instead of an operator-owned ConfigMap, so it can be customised through `components.prometheus.values` in the [IntegrationConfig](concepts/integration-config.md). Lists are replaced, not merged, so setting `serverFiles."prometheus.yml".scrape_configs` replaces all of MTO's scrape jobs.

#### Bug Fixes

- The deprecation notice on `showbackOpts.retentionPeriod` now points to `spec.components.prometheus.values.server.retention`. It previously pointed to `spec.components.prometheus.retention`, a field that does not exist.

!!! note
    Prometheus restarts once during the upgrade as it switches to the chart-rendered ConfigMap. The filtering only affects new data, so existing disk usage goes down gradually as old blocks age out over the retention period.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.10.1             | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.252             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.172             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.7              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.6              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.14           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.7              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.8              | `ghcr.io/stakater/public/template-operator`               |
| `template-operator-v2`    | v0.0.8              | `ghcr.io/stakater/public/template-operator-v2`            |
| `hibernation-operator`    | v0.1.104            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

### v1.10.0

_**September 17, 2026**_

#### Features

- Template Operator v2 can now be deployed alongside MTO by setting `components.templateOperatorV2.mode` to `Managed` in the [IntegrationConfig](concepts/integration-config.md). It is disabled by default.
- Tenant status now reports readiness. `kubectl get tenant` shows a `READY` column, and the `Ready` condition reflects the outcome of every sync instead of always reporting `True`.
- Tenant status now exposes `managedNamespaces`, listing every namespace labeled for the tenant regardless of how it was created.
- FinOps cost collection can now split each query into parallel namespace batches through `CostJob.spec.sharding`, which is intended for clusters where a single cluster-wide query times out.
- FinOps `CostJob` resource requests and limits are now configurable via `spec.resources`.
- MTO Console Cost Analysis and Capacity Planning pages now offer a lens view with filtering, sorting, pagination, and a column picker across the full cost dataset.

#### Enhancements

- `Offering` status now reports `subscriptionFee.period` with an explicit unit suffix, so it can be interpreted without also reading `tickAlignment`.
- Tenant owners can now apply namespace manifests with `oc apply`, which the owner role previously did not permit.
- Manual edits to tenant ClusterRoles and namespace LimitRanges are now reverted immediately instead of on the next scheduled reconcile.
- FinOps cost collection and charge collection jobs now default to an hourly interval instead of every minute.
- Templates upgraded to [v0.1.8](https://docs.stakater.com/template-operator-docs/release-notes/), adding Go template support.
- Hibernation upgraded to [v0.1.104](https://docs.stakater.com/hibernation-operator-docs/release-notes.html), a correctness release for sleep and wake.
- FinOps upgraded to [v0.1.7](https://docs.stakater.com/finops-docs/release-notes/).

#### Bug Fixes

- Increased PostgreSQL resource limits to prevent OOM kills.
- Deleting a tenant with `onDeletePurgeNamespaces: false` no longer strips the tenant label from retained namespaces. Removing that label also removed their LimitRange, RoleBindings, network policy, and Vault role.
- Fixed duplicate tenant users not being reported on Kubernetes.
- Fixed tenant hostname validation warnings being overwritten during the same reconcile.
- Fixed the FinOps collection job discarding environment variables from its job template, which caused retried runs to collect the wrong time window.
- Dependency CRDs are now installed and upgraded with their charts, so they no longer need to be purged manually after an upgrade.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.10.0             | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.252             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.172             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.7              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.6              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.14           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.7              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.8              | `ghcr.io/stakater/public/template-operator`               |
| `template-operator-v2`    | v0.0.8              | `ghcr.io/stakater/public/template-operator-v2`            |
| `hibernation-operator`    | v0.1.104            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

## v1.9.x

### Migration Guide

Follow these steps to upgrade to version 1.9.x from 1.8.x

- For OpenShift: update the channel from `release-1.8` to `release-1.9` in your OLM Subscription.
- For Kubernetes: update the Helm chart version to `1.9.x`.

#### Troubleshooting Steps for Upgrade

- If CRD-related errors occur after upgrade, such as a field not being defined for FinOps CRs, purge the FinOps CRDs and trigger a re-install:

    ```bash
    # Purge FinOps CRDs
    kubectl get crds -o name | grep finops.stakater.com | xargs -r kubectl delete

    # Trigger re-install by deleting the FinOps Operator CR
    kubectl delete finopsoperators.dependencies.tenantoperator.stakater.com -n multi-tenant-operator tenant-operator-finops
    ```

### v1.9.1

_**August 11, 2026**_

#### Enhancements

- FinOps cost data now supports sorting and pagination.

#### Bug Fixes

- Fixed a FinOps Operator issue where an unused materialized view caused resource usage spikes on every FinOps CronJob run.
- Fixed unnecessary DexConfigOperator restarts caused by non-deterministic Dex configuration generation.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.9.1              | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.246             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.172             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.4              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.4              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.12           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.7              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.5              | `ghcr.io/stakater/public/template-operator`               |
| `hibernation-operator`    | v0.1.103            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

### v1.9.0

_**July 16, 2026**_

#### Enhancements

- Bumped FinOps Operator and FinOps Gateway to `v0.1.3`.
- The managed Prometheus instance now defaults to a `retentionSize` of `5GB`, capping the on-disk storage used for metrics.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.9.0              | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.246             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.172             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.3              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.3              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.12           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.6              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.5              | `ghcr.io/stakater/public/template-operator`               |
| `hibernation-operator`    | v0.1.103            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

## v1.8.x

### Migration Guide

Follow these steps to upgrade to version 1.8.x from 1.7.x

- Migrate authentication from Keycloak to [Dex](https://dexidp.io/) before upgrading. See the [DexConfigOperator documentation](https://docs.stakater.com/dco) for configuring connectors, clients, and local users.
- Remove the following Keycloak-specific fields from your IntegrationConfig, as they are no longer honored:
    - `spec.components.ingress.keycloak`
    - `spec.integrations.keycloak`
- For OpenShift: update the channel from `release-1.7` to `release-1.8` in your OLM Subscription.
- For Kubernetes: update the Helm chart version to `1.8.x`.

#### Troubleshooting Steps for Upgrade

- If the MTO Console was already enabled on the previous version, the FinOps CRDs may not be updated automatically after upgrade, which will cause the new `resolvedPricing` field to be missing from the `Offering` status. To fix this, delete the `Offering` CRD and the FinOps Operator CR so they are re-applied on the next reconcile:

    ```bash
    kubectl delete customresourcedefinitions.apiextensions.k8s.io offerings.finops.stakater.com
    kubectl delete finopsoperators.dependencies.tenantoperator.stakater.com -n multi-tenant-operator tenant-operator-finops
    ```

### v1.8.3

_**July 6, 2026**_

#### Features

- MTO web components (Console, Gateway, Dex, and the FinOps gateway) are now served under a **single shared hostname** by default, each on its own path prefix, instead of a separate hostname per component. Configure the shared host via `spec.components.ingress.host` in the [IntegrationConfig](concepts/integration-config.md#ingress). Per-component hosts remain supported for the previous behavior.

#### Migration Notes

- On OpenShift, installs that did not configure any host previously received auto-derived per-component hosts and will now switch to the consolidated shared host. This changes the Dex issuer and all component URLs, so existing OIDC sessions must re-authenticate and external OIDC clients must be updated to the new issuer. To keep the old per-component hostnames, set the per-component host fields (legacy mode).

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.8.3              | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.246             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.172             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.2              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.2              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.11           | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.6              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.5              | `ghcr.io/stakater/public/template-operator`               |
| `hibernation-operator`    | v0.1.103            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

### v1.8.2

_**June 11, 2026**_

#### Features

- MTO Console hibernation settings page now filters namespaces by their labels, disabling namespaces that are already hibernating or sleeping to prevent conflicting selections.
- Added a **Wake** action to the MTO Console [Hibernation](console/hibernation.md) page. Namespaces put to sleep by label can only be woken by deleting the schedule.

#### Enhancements

- Updating a hibernation or sleep schedule now merges the requested namespaces with those already configured instead of replacing them.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.8.2              | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.246             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.171             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.2              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.1              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.10            | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.6              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.5              | `ghcr.io/stakater/public/template-operator`               |
| `hibernation-operator`    | v0.1.103            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

### v1.8.1

_**May 8, 2026**_

#### Breaking Changes

- Removed bundled Keycloak. Authentication now requires Dex, provisioned automatically by the MTO Dependencies Operator and configured via [IntegrationConfig](concepts/integration-config.md).

#### Features

- Added an opt-in flag (`EXPERIMENTAL_NAMESPACE_WEBHOOK_V2`) that restricts tenant members to namespaces labeled for their tenant. Disabled by default.
- MTO Console Cost Analysis export dialog now supports selecting namespace labels when exporting usage data.

#### Enhancements

- `Offering` status now exposes `resolvedPricing`, reflecting the effective pricing resolved from the offering spec along with the timestamp when it was resolved.
- `mto-gateway` now identifies users via the `preferred_username` claim by default, falling back to `email` when the claim is missing. Previously it always used `email`. This can be overridden via the `MTO_GATEWAY_USERNAME_CLAIM` environment variable on the tenant-operator pilot controller.

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`         | v1.8.1              | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`             | 1.0.242             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`             | 1.0.167             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`         | v0.1.2              | `ghcr.io/stakater/public/finops-operator`                 |
| `finops-gateway`          | v0.1.1              | `ghcr.io/stakater/public/finops-gateway`                  |
| `mto-dependencies-operator` | v0.0.8            | `ghcr.io/stakater/public/mto-dependencies-operator`       |
| `dex-config-operator`     | v0.0.6              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`       | v0.1.5              | `ghcr.io/stakater/public/template-operator`               |
| `hibernation-operator`    | v0.1.103            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`              | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `dex`                     | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`              | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`      | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`                | 1.117.3             | `ghcr.io/opencost/opencost`                               |

!!! note
    v1.8.0 is an unreleased version; all its changes ship in v1.8.1.

## v1.7.x

### Migration Guide

Follow these steps to upgrade to version 1.7.x from 1.6.x

- Remove `hibernation` field from the Tenant CR if it exists
- For OpenShift: update the channel from `release-1.6` to `release-1.7` in your OLM Subscription.
- For Kubernetes: update the Helm chart version to `1.7.x`.

### v1.7.0

_**April 14, 2026**_

#### Breaking Changes

- Removed hibernation-related fields from the [Tenant CR](concepts/tenant.md). See [Hibernation Operator](https://docs.stakater.com/hibernation-operator) to configure hibernation for a tenant.

#### Bug Fixes & Enhancements

- Bumped FinOps Operator to `v0.1.1`.
- Added a new Tenants API to the Tenant controller to support [kubectl-tenant](cli/overview.md).

#### Component Updates

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`       | v1.7.0              | `ghcr.io/stakater/public/mto/tenant-operator`             |
| `mto-console`           | 1.0.237             | `ghcr.io/stakater/public/mto/mto-console`                 |
| `mto-gateway`           | 1.0.164             | `ghcr.io/stakater/public/mto/mto-gateway`                 |
| `finops-operator`       | v0.1.1              | `ghcr.io/stakater/public/finops-operator`                 |
| `dex-config-operator`   | v0.0.6              | `ghcr.io/stakater/public/dex-config-operator`             |
| `template-operator`     | v0.1.5              | `ghcr.io/stakater/public/template-operator`               |
| `hibernation-operator`  | v0.1.103            | `ghcr.io/stakater/public/hibernation-operator`            |
| `postgresql`            | 18.2                | `ghcr.io/stakater/public/mto/postgresql`                  |
| `keycloak`              | 24.0.5              | `ghcr.io/stakater/public/mto/keycloak`                    |
| `dex`                   | v0.0.1              | `ghcr.io/stakater/public/mto/dex`                         |
| `prometheus`            | v2.55.1             | `quay.io/prometheus/prometheus`                           |
| `kube-state-metrics`    | v2.17.0             | `registry.k8s.io/kube-state-metrics/kube-state-metrics`   |
| `opencost`              | 1.117.3             | `ghcr.io/opencost/opencost`                               |

## v1.6.x

To upgrade to version 1.6.x from 1.5.x:

- For OpenShift: Update the channel from `release-1.5` to `release-1.6` in your OLM Subscription.
- For Kubernetes: Update the Helm chart version to 1.6.x.

### v1.6.2

_**April 2, 2026**_

## Bug Fixes & Enhancements

- Legacy resources are now automatically cleaned up from the cluster after upgrade.

- The following resources have been renamed to avoid conflicts during the upgrade:

  | Resource Type | Old Name | New Name | Purpose |
  |---|---|---|---|
  | Secret | `mto-postgresql` | `tenant-operator-postgresql` | Stores database connection information |
  | `OpenCost` CR | `opencost-gateway` | `tenant-operator-opencost` | Deploys the OpenCost chart via the Dependencies Operator |
  | `Prometheus` CR | `prometheus` | `tenant-operator-prometheus` | Deploys the Prometheus chart via the Dependencies Operator |
  | `FinOpsOperator` CR | `finops-operator` | `tenant-operator-finops` | Deploys the FinOps Operator via the Dependencies Operator |

## Troubleshooting Steps for Upgrade

- If you experience issues fetching data or notice missing data in the MTO Console, restart the `tenant-operator-db-controller` pod.

### v1.6.1

_**March 18, 2026**_

## Bug Fixes

- Fix for some pods deployed by `FinopsOperator` CR crashing after the upgrade

### v1.6.0

_**March 6, 2026**_

#### Features

- Support for [Dex](https://dexidp.io/) as an authentication service. Users can now use Dex instead of Keycloak for authentication. This feature also introduces the DexConfigOperator, which simplifies configuring Dex on Kubernetes.

- Support for bringing your own dependencies. Users can now bring their own PostgreSQL, Prometheus, OpenCost, or Dex instances and use them with MTO.

- MTO now bundles the FinOps Operator to power showback features.

- Added the MTO Dependencies Operator, a Helm-based operator that manages the lifecycle of MTO's dependencies, including FinOps Operator, Dex, DexConfigOperator, Prometheus, OpenCost, and PostgreSQL.

- Users can now configure values for each MTO component via [IntegrationConfig](concepts/integration-config.md).

## v1.5.x

To upgrade to version 1.5.x from earlier minor versions, follow this migration guide:

1. Uninstall the `Multi Tenant Operator` from your cluster to ensure a safe migration.

1. Reinstall with the newer version:
    - For OpenShift: Update the channel to `release-1.5` in your Subscription.
    - For Kubernetes: Update the Helm chart version to 1.5.x.

1. Migrate `ResourceSupervisor` CRs to `ClusterResourceSupervisor`. Refer to [Setup ClusterResourceSupervisor](https://docs.stakater.com/hibernation-operator/latest/how-to-guides/create-cluster-resource-supervisor.html) for detailed instructions.

### v1.5.2

_**February 17, 2026**_

#### Features

- Now exposing more information about tenant available resources in tenant status: Quota, IngressClasses, PodPriorityClasses

#### Bug Fixes

- Namespace labels were not always added during creation, but patched after creation, which could lead to problems with [OVN-kubenretes](https://ovn-kubernetes.io/) on OpenShift
- Tenant controller deadlock when tenant with `onDeletePurgeNamespaces: true` with non-deletable namespaces are deleted.

#### Changes to behavior

- When a tenant with `onDeletePurgeNamespaces: true` is deleted, the operator no longer blocks the reconciler waiting for all namespaces to be deleted. Instead it will keep the finalizer and report which namespaces are not deleted in it's status conditions and only clean up after all namespaces have been successfully deleted.

### v1.5.1

_**November 10, 2025**_

#### Bug Fixes

- Fixed namespace metadata not being applied during tenant namespace creation.
- Visual improvements and bug fixes in MTO Console.

### v1.5.0

_**October 7, 2025**_

#### Features

- Separation of [Hibernation Operator](https://docs.stakater.com/hibernation-operator/latest/index.html) as a standalone child operator.
- Split `ResourceSupervisor` CRD into [`ClusterResourceSupervisor`](https://docs.stakater.com/hibernation-operator/latest/kubernetes-resources/cluster-resource-supervisor.html) and [`ResourceSupervisor`](https://docs.stakater.com/hibernation-operator/latest/kubernetes-resources/resource-supervisor.html) for improved resource scope management.
- Migrated `*ResourceSupervisor` CRDs to the `hibernation.stakater.com` API Group.

#### Enhancements

- Path-based routing for MTO Console.

## v1.4.x

To switch to 1.4.x version from earlier minor versions, following migration guide needs to be followed:

1. Uninstall `Multi Tenant Operator` Operator from your cluster for safe migration.

1. Reinstall with the newer version. For OpenShift, change the channel to `release-1.4` in Subscription. For Kubernetes, change the helm chart version to 1.4.x.

1. All the old `Templates`, `TemplateInstances` and `TemplateGroupInstances` will create duplicate resources with the new `API Groups`. `TemplateGroupInstances` will be duplicated to `ClusterTemplateInstances`.

1. Delete the old resources after child resources have been adopted by the new CRs.

1. If you are using GitOps, for all the Templating related resources, please change `apiVersion` field from `tenantoperator.stakater.com/v1alpha1` to `templates.stakater.com/v1alpha1`. For `TemplateGroupInstance` resources, please also rename the `Kind` field to `ClusterTemplateInstance`.

This migration is of non-destructive nature because resources are transferred to the new CRs via code, so when you delete the old CRs, they will not delete child resources with them.

### v1.4.2

_**September 8, 2025**_

#### Enhancements

- Updated Console image to have the latest design for `Showback Export functionality`, letting users download CSV with usage data of their Tenant namespaces.

#### Bug Fixes

- Fix authorization issues for Template UI in Console.
- Fix YAML rendering of resources in Console.

### v1.4.1

_**September 5, 2025**_

#### Enhancements

- Added `storageclasses` to Tenant status for tracking of available `Storage Classes` for a tenant

### v1.4.0

_**August 26, 2025**_

#### Features

- Separation of [Template Operator](https://docs.stakater.com/template-operator/latest/index.html) as a child operator
- Renaming of `Template Group Instance` CR to `Cluster Template Instance` for clarity
- Transferring `Template`, `TemplateInstance` and `ClusterTemplateInstance` CRs to a separate API Group `templates.stakater.com`
- Added [HostValidationConfig](https://docs.stakater.com/mto/main/kubernetes-resources/tenant/tenant-overview.html#hostname-validation) for validation of host names in `Ingresses` and `Routes`.

#### Enhancements

- Separation of all Database related functions in a separate controller called `database-controller`

#### Bug Fixes

- RBAC fixes for Node Filters page on MTO Console

## v1.3.x

### v1.3.0

_**June 11, 2025**_

#### Features

- Option to deny services with specific service accounts via [Tenant CR](concepts/tenant.md#service-accounts)
- Option to only allow pods with specific priority classes via [Tenant CR](concepts/tenant.md#pod-priority-classes)
- Option to only allow pods with specified image registries via [Tenant CR](concepts/tenant.md#image-registries)
- Option to block services of type nodePort via [Integration Config CR](concepts/integration-config.md#network)
- Option to block pods with host ports via [Integration Config CR](concepts/integration-config.md#network)

#### Enhancements

- Retention Period is now configurable via [Integration Config CR](concepts/integration-config.md#network)
- Dynamic provisioning of global Vault policies
- Error reporting via status conditions in namespace controller
- Error reporting via status conditions in tenant controller
- Error reporting via status conditions in integration config controller
- Removed kube RBAC proxy

#### Bug Fixes

- Fixed keycloak token expiring in pilot controller

## v1.2.x

### v1.2.1

- Re-certified v1.2.0 for OpenShift versions as v1.2.1, with open value in versions. From now on, MTO will be available automatically on every new OpenShift version.

### v1.2.0

_**March 19, 2025**_

- Newly released on RedHat OperatorHub for OpenShift 4.17 and 4.18 as well.

#### Features

- Added the option to select [Ingress class per tenant](concepts/tenant.md#ingress-classes) via Tenant CR
- Added CRUD for [Quota](console/quotas.md) and [Tenant](console/tenants.md) CR via console.
- Added support for [AWS CloudCosts integration in Opencost](https://docs.stakater.com/mto/1.2/integrations/aws-pricing.html)
- Added support for [node label filtering on Capacity Planning page](console/capacity-planning.md)

#### Enhancements

- Addition of percentage column in Cost Analysis data for better insights.
- Keycloak upgrade from `24.0.5` to `25.0.6`.
- Minor dependencies upgrade.

#### Pre-Upgrade Checklist

Before upgrading to v1.2.0, perform the following steps:

- Disable `console` in the integration config.

#### Post-Upgrade Checklist

- Enable `console` in the integration config. [Link](getting-started/installation/openshift.md#enabling-console)
- Delete `PersistentVolumeClaim` named `postgresql-data-mto-postgresql-0` and Pod named `mto-postgresql-0` for keycloak to reconfigure itself on the newer version.
- Delete all pods in `multi-tenant-operator` namespace having `controller` in their name, so data can be populated into the console again.

## v1.1.x

### v1.1.0

_**January 27, 2025**_

#### Features

- Added [Azure Pricing](https://docs.stakater.com/mto/1.1/how-to-guides/azure-pricing.html) support for Opencost via [Integration Config](concepts/integration-config.md#azure-pricing).
- Added option to disable `Intra-tenant Networking` via [Integration Config](concepts/integration-config.md#tenantpolicies).
- Added [Storage class per tenant](concepts/tenant.md#storage-classes) support via Tenant CR.
- Added option to override component images.
- Added support to add/update `Casbin` policies via `tenant-operator-casbin-config` ConfigMap.

#### Enhancements

- Refactor `Casbin` model handling to use embedded files and simplify configuration.
- Switched to `Bitnami` images from `RedHat` images.
- Dependencies upgrade to kubernetes 1.29.8 and controller-runtime 0.17.6.

#### Fixes

- Fix components under IC for tenant-operator chart.
- Fix for IC controller where reconciliation request was triggered with added user's name.
- Fix a bug in Vault policies where editor role had incorrect permissions.
- Fix a bug in sandbox creations where sandbox namespaces were not being created if there were only groups in the tenant.
- Fix for IC controller where it would not reconcile if the cluster had too many ConfigMaps, making the informer cache too big to be watched.

#### Pre-Upgrade Checklist

Before upgrading to v1.1.0, perform the following steps:

- Disable `console` in the integration config.
- Remove the `tenant-operator-casbin-config` ConfigMap from the `multi-tenant-operator` namespace, if it exists.

#### Post-Upgrade Checklist

- Enable `console` in the integration config. [Link](getting-started/installation/openshift.md#enabling-console)
- If the `prometheus-server` pod is failing, ensure that only one `prometheus-server` deployment exists in the `multi-tenant-operator` namespace. If multiple deployments exist, delete the older one.

#### Components

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`       | v1.1.0              | `ghcr.io/stakater/public/mto/tenant-operator`    |
| `mto-console`           | 1.0.147             | `ghcr.io/stakater/public/mto/mto-console`        |
| `mto-gateway`           | 1.0.134             | `ghcr.io/stakater/public/mto/mto-gateway`        |
| `showback`              | v0.0.15             | `ghcr.io/stakater/public/mto/showback`           |
| `keycloak`              | 24.0.5              | `ghcr.io/stakater/public/mto/keycloak`           |
| `kube-state-metrics`    | v2.8.0              | `ghcr.io/stakater/public/mto/kube-state-metrics` |
| `postgresql`            | 15.0.0-debian-11-r1 | `ghcr.io/stakater/public/mto/postgresql`         |
| `kube-rbac-proxy`       | v0.16.0             | `ghcr.io/stakater/public/mto/kube-rbac-proxy`    |
| `opencost`              | 1.113.0             | `ghcr.io/stakater/public/mto/opencost`           |
| `prometheus`            | 2.55.1-debian-12-r4 | `ghcr.io/stakater/public/mto/prometheus`         |

## v1.0.x

### v1.0.0

_**October 16, 2024**_

#### Features

- Added [capacity planning](console/capacity-planning.md) feature on MTO Console to view resource usage of tenants based in their request and limits
- Added [hibernation](console/hibernation.md) feature on MTO Console to view and manage hibernated namespaces and hibernate/unhibernate namespaces

#### Enhancements

- Increased the retention period of Prometheus to seven days
- Changed client for quota template IC pod to enable debugging
- Removed finalizers from namespaces: Having finalizers on namespaces have caused problems in the past especially when MTO previously ran on the cluster but is removed afterward, making namespaces stuck in deletion due to the presence of finalizers added by MTO
- Optimize cache for IC controller: Updated IC controller to not cache full CM objects but only their metadata, optimizing the size of the actual cache being created
- Added basic implementation for privileged users
- Removed limits from resources deployed via Pilot Controller
- Added user info support for database operations
- Updated image versions for Keycloak, MTO Console, and MTO Gateway
- Added job to create user for `Casbin` and embed configurations

#### Fixes

- Updated ConfigMap predicate to not compare data
- Restructure and fix `Casbin` rule creation: `Casbin` rules for privileged user and groups were missing that caused issue while accessing MTO Console

#### Components

| Name | Tag | Image |
| --- | --- | --- |
| `tenant-operator`       | v1.0.0       | `ghcr.io/stakater/public/tenant-operator`       |
| `mto-console`           | 1.0.134      | `ghcr.io/stakater/mto-console`                  |
| `mto-gateway`           | 1.0.118      | `ghcr.io/stakater/mto-gateway`                  |
| `keycloak`              | 24.0.5       | `ghcr.io/stakater/mto/keycloak`                 |
| `kube-state-metrics`    | v2.8.0       | `ghcr.io/stakater/mto/kube-state-metrics`       |
| `postgresql-15`         | 1-15         | `ghcr.io/stakater/mto/postgresql-15`            |
| `showback`              | v0.0.12      | `ghcr.io/stakater/showback`                     |
| `configmap-reload`      | v0.13.0      | `ghcr.io/jimmidyson/configmap-reload`           |
| `kube-rbac-proxy`       | v0.11.0      | `gcr.io/kubebuilder/kube-rbac-proxy`            |
| `kubecost-cost-model`   | 1.108.0      | `quay.io/kubecost1/kubecost-cost-model`         |
| `prometheus`            | v2.41.0      | `quay.io/prometheus/prometheus`                 |
| `pushgateway`           | v1.5.1       | `quay.io/prometheus/pushgateway`                |

## v0.12.x

### v0.12.19

#### Fix

- Fixed a recurring issue in the Extensions controller where status changes were triggering unnecessary reconciliation loops.
- Resolved a visibility issue where labels and annotations for sandbox namespaces were not appearing in the extension's status.
- Addressed an issue where AppProject was being deleted upon extension CR deletion, regardless of the `onDeletePurgeAppProject` field value.
- Optimized memory usage for Keycloak to address high consumption issues.
- Resolved an issue that was causing a panic in the Extension Controller when the IntegrationConfig (IC) was not present.
- Fixed an issue where the status was not being correctly updated when the entire Metadata block was removed from the Tenant specification.

### v0.12.13

#### Fix

- Resolved an issue that was preventing Vault from authenticating using the `kubernetes` authentication method.
- Addressed an issue where changes to the IntegrationConfig were not updating the destination namespaces in ArgoCD's AppProject.
- Fixed a problem where the tenant controller was preventing namespace deletion if it failed to delete external dependencies, such as Vault.

### v0.12.1

#### Fix

- Resolved memory consumption problems in multiple controllers by reducing the number of reconciliations.

### v0.12.0

#### Feature

#### Enhanced

- Updated Tenant CR to v1beta3, more details in [Tenant CRD](concepts/tenant.md)
- Added custom pricing support for Opencost, more details in [Opencost](concepts/integration-config.md#custom-pricing)

#### Fix

- Resolved an issue in Templates that prevented the deployment of public helm charts.

## v0.11.x

### v0.11.0

#### Feature

- Added support for configuring external keycloak in `integrationconfig`.
- Added free tier support that allows creation of 2 tenants without license.

## v0.10.x

### v0.10.6

#### Fix

- Fixed broken logs for namespace webhook where username and namespace were used interchangeably after a recent update

#### Enhanced

- Made log messages more elaborate and consistent in one format for namespace webhook

### v0.10.5

#### Fix

- `TemplateGroupInstance` controller now correctly updates the `TemplateGroupInstance` custom resource status and the namespace count upon the deletion of a namespace.
- Conflict between `TemplateGroupInstance` controller and `kube-contoller-manager` over mentioning of secret names in `secrets` or `imagePullSecrets` field in `ServiceAccounts` has been fixed by temporarily ignoring updates to or from `ServiceAccounts`.

#### Enhanced

- Privileged service accounts mentioned in the `IntegrationConfig` have now access over all types of namespaces. Previously operations were denied on orphaned namespaces (the namespaces which are not part of both privileged and tenant scope). More info in [Troubleshooting Guide](troubleshooting.md)
- `TemplateGroupInstance` controller now ensures that its underlying resources are force-synced when a namespace is created or deleted.
- Optimizations were made to ensure the reconciler in the TGI controller runs only once per watch event, reducing reconcile times.
- The `TemplateGroupInstance` reconcile flow has been refined to process only the namespace for which the event was received, streamlining resource creation/deletion and improving overall efficiency.
- Introduced new metrics to enhance the monitoring capabilities of the operator.

### v0.10.0

#### Feature

- Added support for caching for MTO Console using PostgreSQL as caching layer.
- Added support for custom metrics with Template, Template Instance and Cluster Template Instance.
- Graph visualization of Tenant and its associated resources on MTO Console.
- Tenant and Admin level authz/authn support within MTO Console and Gateway.
- Now in MTO console you can view cost of different Tenant resources with different date, resource type and additional filters.
- MTO can now create a default keycloak realm, client and `mto-admin` user for Console.
- Implemented Cluster Resource Quota for vanilla Kubernetes platform type.
- Dependency of TLS secrets for MTO Webhook.
- Added Helm Chart that would be used for installing MTO over Kubernetes.
    - And it comes with default Cert Manager manifests for certificates.
- Support for MTO e2e.

#### Fix

- Updated CreateMergePatch to MergeMergePatches to address issues caused by losing `resourceVersion` and UID when converting `oldObject` to `newObject`. This prevents problems when the object is edited by another controller.
- In Template Resource distribution for Secret type, we now consider the source's Secret field type, preventing default creation as Opaque regardless of the source's actual type.
- Enhanced admin permissions for tenant role in Vault to include Create, Update, Delete alongside existing Read and List privileges for the common-shared-secrets path. Viewers now have Read permission.

#### Enhanced

- Started to support Kubernetes along with OpenShift as platform type.
- Support of MTO's PostgreSQL instance as persistent storage for keycloak.
- `kube:admin` is now bypassed by default to perform operations, earlier `kube:admin` needed to be mentioned in respective tenants to give it access over namespaces.

## v0.9.x

### v0.9.4

- enhance: Removed Quota's default support of adding it to Tenant CR in `spec.quota`, if `quota.tenantoperator.stakater.com/is-default: "true"` annotation is present
- fix: ValidatingWebhookConfiguration CRs are now owned by OLM, to handle cleanup upon operator uninstall
- enhance: TemplateGroupInstance CRs now actively watch the resources they apply, and perform functions to make sure they are in sync with the state mentioned in their respective Templates

### v0.9.2

- fix: Values within TemplateInstances created via Tenants will no longer be duplicated on Tenant CR update
- fix: Fixed a bug that made private namespaces become public

### v0.9.1

- fix: Allow namespace controller to reconcile without crashing, if no IC exists
- fix: In case a group mentioned in IC doesn't exist, it won't block reconciliation or editing of MTO's manifests

### v0.9.0

- feat: Added console for tenants, templates and integration config
- feat: Added support for custom realm name for RHSSO integration in Integration Config
- feat: Add multiple status conditions to tenant and TGI for success and failure cases
- feat: Show error messages with tenant and TGI status
- fix: Stop reconciliation breaking for tenant and TGI, instead continue and show warnings
- fix: Disable TGI/TI reconcile if mentioned template is not found.
- fix: Disable repeated users webhook in tenant
- enhance: Reduced API calls
- enhance: General enhancements and improvements
- chore: Update dependencies

#### Enabling console

- To enable console visit [Installation](getting-started/installation/openshift.md), and add config to subscription for OperatorHub based installation.

## v0.8.x

### v0.8.3

- fix: Reconcile namespaces when the group spec for tenants is changed, so new `rolebindings` can be created for them

### v0.8.1

- fix: Updated release pipelines

### v0.8.0

- feat: Allow custom roles for each tenant via label selector, more details in [custom roles document](guides/custom-roles.md)
    - Roles mapping is a required field in [MTO's IntegrationConfig](concepts/integration-config.md). By default, it will always be filled with OpenShift's admin/edit/view roles
    - Ensure that mentioned roles exist within the cluster
    - Remove coupling with OpenShift's built-in admin/edit/view roles
- feat: Removed coupling of ResourceSupervisor and Tenant resources
    - Added list of namespaces to hibernate within the ResourceSupervisor resource
    - Ensured that the same namespace cannot be added to two different Resource Supervisors
    - Moved ResourceSupervisor into a separate pod
    - Improved logs
- fix: Remove bug from tenant's common and specific metadata
- fix: Add missing field to Tenant's conversion webhook
- fix: Fix panic in ResourceSupervisor sleep functionality due to sending on closed channel
- chore: Update dependencies

## v0.7.x

### v0.7.4

- maintain: Automate certification of new MTO releases on RedHat's Operator Hub

### v0.7.3

- feat: Updated Tenant CR to provide Tenant level AppProject permissions

### v0.7.2

- feat: Add support to map Secrets/ConfigMaps from one namespace to other namespaces using TI. Secrets/ConfigMaps will only be mapped if their namespaces belong to same Tenant

### v0.7.1

- feat: Add option to keep AppProjects created by Multi Tenant Operator in case Tenant is deleted. By default, AppProjects get deleted
- fix: Status now updates after namespaces are created
- maintain: Changes to Helm chart's default behaviour

### v0.7.0

- feat: Add support to map Secrets/ConfigMaps from one namespace to other namespaces using TGI. Resources can be mapped from one Tenant's namespaces to some other Tenant's namespaces
- feat: Allow creation of sandboxes that are private to the user
- feat: Allow creation of namespaces without tenant prefix from within tenant spec
- fix: Webhook changes will now be updated without manual intervention
- maintain: Updated Tenant CR version from v1beta1 to v1beta2. Conversion webhook is added to facilitate transition to new version
    - see [Tenant spec](concepts/tenant.md) for updated spec
- enhance: Better automated testing

## v0.6.x

### v0.6.1

- fix: Update MTO service-account name in environment variable

### v0.6.0

- feat: Add support to ArgoCD AppProjects created by Tenant Controller to have their sync disabled when relevant namespaces are hibernating
- feat: Add validation webhook for ResourceSupervisor
- fix: Delete ResourceSupervisor when hibernation is removed from tenant CR
- fix: CRQ and limit range not updating when quota changes
- fix: ArgoCD AppProjects created by Tenant Controller not updating when Tenant label is added to an existing namespace
- fix: Namespace workflow for TGI
- fix: ResourceSupervisor deletion workflow
- fix: Update RHSSO user filter for Vault integration
- fix: Update regex of namespace names in tenant CRD
- enhance: Optimize TGI and TI performance under load
- maintain: Bump Operator-SDK and Dependencies version

## v0.5.x

### v0.5.4

- fix: Update Helm dependency to v3.8.2

### v0.5.3

- fix: Add support for parameters in Helm `chartRepository` in templates

### v0.5.2

- fix: Add service name prefix for webhooks

### v0.5.1

- fix: ResourceSupervisor CR no longer requires a field for the Tenant name

### v0.5.0

- feat: Add support for tenant namespaces off-boarding.
- feat: Add tenant webhook for spec validation

- fix: TemplateGroupInstance now cleans up leftover Template resources from namespaces that are no longer part of TGI namespace selector
- fix: Fixed hibernation sync issue

- enhance: Update tenant spec for applying common/specific namespace labels/annotations. For more details check out [commonMetadata & SpecificMetadata](guides/assign-metadata.md)
- enhance: Add support for multi-pod architecture for Operator-Hub

- chore: Remove conversion webhook for Quota and Tenant

## v0.4.x

### v0.4.7

- feat: Add hibernation of StatefulSets and Deployments based on a timer
- feat: [New custom resource](guides/hibernate-tenant.md) that handles hibernation

### v0.4.6

- fix: Revert v0.4.4

### v0.4.5

- feat: Add support for applying labels/annotation on specific namespaces

### v0.4.4

- fix: Update `privilegedNamespaces` regex

### v0.4.3

- fix: IntegrationConfig will now be synced in all pods

### v0.4.2

- feat: Added support to distribute common labels and annotations to tenant namespaces

### v0.4.1

- fix: Update dependencies to latest version

### v0.4.0

- feat: Controllers are now separated into individual pods

## v0.3.x

### v0.3.33

- fix: Optimize namespace reconciliation

### v0.3.33

- fix: Revert v0.3.29 change till webhook network issue isn't resolved

### v0.3.33

- fix: Execute webhook and controller of matching custom resource in same pod

### v0.3.30

- feat: Namespace controller will now trigger TemplateGroupInstance when a new matching namespace is created

### v0.3.29

- feat: Controllers are now separated into individual pods

### v0.3.28

- fix: Enhancement of TemplateGroupInstance Namespace event listener

### v0.3.27

- feat: TemplateGroupInstance will create resources instantly whenever a Namespace with matching labels is created

### v0.3.26

- fix: Update reconciliation frequency of TemplateGroupInstance

### v0.3.25

- feat: TemplateGroupInstance will now directly create template resources instead of creating TemplateInstances

#### Migrating from previous version

- To migrate to Tenant-Operator:v0.3.25 perform the following steps
    - Downscale Tenant-Operator deployment by setting the replicas count to 0
    - Delete TemplateInstances created by TemplateGroupInstance (Naming convention of TemplateInstance created by TemplateGroupInstance is `group-{Template.Name}`)
    - Update version of Tenant-Operator to v0.3.25 and set the replicas count to 2. After Tenant-Operator pods are up TemplateGroupInstance will create the missing resources

### v0.3.24

- feat: Add feature to allow ArgoCD to sync specific cluster scoped custom resources, configurable via Integration Config. More details in [relevant docs](concepts/integration-config.md#argocd)

### v0.3.23

- feat: Added concurrent reconcilers for template instance controller

### v0.3.22

- feat: Added validation webhook to prevent Tenant owners from creating RoleBindings with kind 'Group' or 'User'
- fix: Removed redundant logs for namespace webhook
- fix: Added missing check for users in a tenant owner's groups in namespace validation webhook
- fix: General enhancements and improvements

> ⚠️ Known Issues

- `caBundle` field in validation webhooks is not being populated for newly added webhooks. A temporary fix is to edit the validation webhook configuration manifest without the `caBundle` field added in any webhook, so OpenShift can add it to all fields simultaneously
    - Edit the `ValidatingWebhookConfiguration` `multi-tenant-operator-validating-webhook-configuration` by removing all the `caBundle` fields of all webhooks
    - Save the manifest
    - Verify that all `caBundle` fields have been populated
    - Restart Tenant-Operator pods

### v0.3.21

- feat: Added ClusterRole manager rules extension

### v0.3.20

- fix: Fixed the recreation of underlying template resources, if resources were deleted

### v0.3.19

- feat: Namespace webhook FailurePolicy is now set to Ignore instead of Fail
- fix: Fixed config not being updated in namespace webhook when Integration Config is updated
- fix: Fixed a crash that occurred in case of ArgoCD in Integration Config was not set during deletion of Tenant resource

> ⚠️ apiVersion `v1alpha1` of Tenant and Quota custom resources has been deprecated and is scheduled to be removed in the future. The following links contain the updated structure of both resources
>
> - [Quota v1beta1](concepts/quota.md)
> - [Tenant v1beta1](concepts/tenant.md)

### v0.3.18

- fix: Add ArgoCD namespace to destination namespaces for App Projects

### v0.3.17

- fix: Cluster administrator's permission will now have higher precedence on privileged namespaces

### v0.3.16

- fix: Add groups mentioned in Tenant CR to ArgoCD App Project manifests' RBAC

### v0.3.15

- feat: Add validation webhook for TemplateInstance & TemplateGroupInstance to prevent their creation in case the Template they reference does not exist

### v0.3.14

- feat: Added Validation Webhook for Quota to prevent its deletion when a reference to it exists in any Tenant
- feat: Added Validation Webhook for Template to prevent its deletion when a reference to it exists in any Tenant, TemplateGroupInstance or TemplateInstance
- fix: Fixed a crash that occurred in case Integration Config was not found

### v0.3.13

- feat: Multi Tenant Operator will now consider all namespaces to be managed if any default Integration Config is not found

### v0.3.12

- fix: General enhancements and improvements

### v0.3.11

- fix: Fix Quota's conversion webhook converting the wrong LimitRange field

### v0.3.10

- fix: Fix Quota's LimitRange to its intended design by being an optional field

### v0.3.9

- feat: Add ability to prevent certain resources from syncing via ArgoCD

### v0.3.8

- feat: Add default annotation to OpenShift Projects that show description about the Project

### v0.3.7

- fix: Fix a typo in Multi Tenant Operator's Helm release

### v0.3.6

- fix: Fix ArgoCD's `destinationNamespaces` created by Multi Tenant Operator

### v0.3.5

- fix: Change sandbox creation from 1 for each group to 1 for each user in a group

### v0.3.4

- feat: Support creation of sandboxes for each group

### v0.3.3

- feat: Add ability to create namespaces from a list of namespace prefixes listed in the Tenant CR

### v0.3.2

- refactor: Restructure Quota CR, more details in [relevant docs](concepts/quota.md)
- feat: Add support for adding LimitRanges in Quota
- feat: Add conversion webhook to convert existing v1alpha1 versions of quota to v1beta1

### v0.3.1

- feat: Add ability to create ArgoCD AppProjects per tenant, more details in [relevant docs](extensions/argocd.md)

### v0.3.0

- feat: Add support to add groups in addition to users as tenant members

## v0.2.x

### v0.2.33

- refactor: Restructure Tenant spec, more details in [relevant docs](concepts/tenant.md)
- feat: Add conversion webhook to convert existing v1alpha1 versions of tenant to v1beta1

### v0.2.32

- refactor: Restructure integration config spec, more details in [relevant docs][def]
- feat: Allow users to input custom regex in certain fields inside of integration config, more details in [relevant docs](concepts/integration-config.md)

### v0.2.31

- feat: Add limit range for `kube-RBAC-proxy`

[def]: concepts/integration-config.md

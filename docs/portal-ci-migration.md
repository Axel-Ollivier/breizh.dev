# Portal deployment cutover

## Build and deploy are separate

- **Breizh.dev → Actions → Build Breizh.dev portal** (`.github/workflows/build-portal.yml`):
  pull requests build without publishing. Pushes to `main`, `develop`,
  `staging/**` and `feature/**` in the canonical repository publish
  `ghcr.io/axel-ollivier/breizhdev-portal:sha-<full commit SHA>`. The workflow
  must already be present on the selected branch. The tag locates the
  candidate; Infra deploys its immutable digest. This workflow does not use
  SSH or deploy the image.
- **Infra → Actions → Deploy project**: choose `breizhdev` and the environment.
  For staging, use a publisher-enabled branch and wait for its image build
  before dispatching. For production, select an exact commit on `main` or
  promote the recorded digest from a validated staging run. Access to the VPS
  and to any private registry packages is configured through Infra.

## Cutover order

1. While the older workflow is still on `main`, it remains the legacy publisher
   for the mini-apps. Verify that the standalone Bingo and Krampouezh workflows
   have published usable candidates and that Infra can read them before
   retiring the monorepo publisher. A passing PR build is not a published image.
2. Keep the environment flags off while reviewing. Once staging is set up and
   enabled, run the portal pilot via Infra using a known publisher-enabled
   staging ref. Verify the staging domain before enabling production separately.
3. After cutover, the portal, Bingo and Krampouezh build independently.
   Deploy them through Infra, not an app repository. Keep the existing
   production Compose file and data volumes. Make sure legacy jobs have
   finished and cannot overwrite the shared Compose file before the first
   Infra production release.
4. Retire the old app-repository deployment secrets only once their remaining
   consumers are accounted for. Merging this PR does not restart containers.

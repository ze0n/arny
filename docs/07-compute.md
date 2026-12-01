> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 07 — What "AWS credits" and "shared compute" actually mean

## What the organizers have said

- Marina's post: supported by "**Claude** and **AWS Startups**".
- Organizer email: "Each team will be given a submission link for their project **and shared compute**."
- Organizer email: "On Monday, you will receive another notification with resources for the event,
  including **Claude API credits** and **access to compute via AWS**."

## Reading those words

**"AWS Startups"** is AWS's startup programme — the vehicle behind **AWS Activate** credits. A51, as a
startup, almost certainly has an Activate credit pool and is sharing it. That means credits sit in
**A51's AWS organisation**, not in an account you own.

**"Shared compute", singular, per team** is the operative phrase. The realistic shapes, most to least
likely:

1. **A pre-provisioned instance or SageMaker/EC2 environment per team**, created by A51 in their
   account, that you SSH or notebook into. You get a GPU, a key, and no console.
2. **An IAM user in A51's account** with a budget and a permitted region/instance type.
3. **A promotional credit code** you apply to your own AWS account. Least likely given "shared", and
   the one that needs the most work from you.

**The trap, and it is a real one:** an AWS credit balance is **not** the ability to launch a GPU. New
and sub-accounts routinely have **EC2 GPU vCPU service quotas of zero**. Raising a quota takes hours
to days of AWS support turnaround — far longer than this hackathon. If the organizers hand out credits
without pre-raised quotas, nobody gets a GPU on day 1. Someone needs to have checked this in advance.

### Update: the resources page is more specific

A51's resources page (captured verbatim in `11-resources-page-verbatim.md`) says: "Cloud compute
provided for the event through AWS. **Access details, credits, and setup instructions for GPU
instances.** … follow the onboarding guide to spin up an environment with the **foundation models
pre-installed**."

That resolves most of the ambiguity below in the good direction: there is an **onboarding guide**, you
spin up **GPU instances**, and **foundation models are pre-installed**. The quota trap is therefore
probably already handled by the organizers. Two consequences:

- **Still pre-download at home.** You don't know *which* models are pre-installed, and a local fallback
  costs you one evening.
- **Foundation models won't differentiate you.** If every team gets them pre-installed, the edge has to
  come from the split design, the treatment of the circuit readout, and the design panel — not from
  having RNA-FM.

## What to ask the organizers, now

Send this before Monday. It is a reasonable, useful question and it marks you as someone who has
done this before:

> Regarding the AWS compute for InterfaceHack — could you clarify the form it takes? Specifically:
> (1) will teams get access to a pre-provisioned GPU instance in A51's account, or credits applied to
> our own accounts? (2) If the latter, have the EC2 GPU service quotas (G/P instance vCPUs) already
> been raised in the relevant region — a fresh account defaults to zero and the quota increase takes
> longer than the hackathon. (3) Which instance types and region should we expect, so we can match our
> environment? (4) Is there shared persistent storage (S3/EFS) for cached model weights, or should each
> team bring its own?
>
> Also: will the dataset be available for download at the start, and are external pretrained models
> and public datasets permitted?

That last paragraph is the more important one. Ask it regardless.

## Instance types, if you get the choice

| Type | GPU | VRAM | Good for |
|---|---|---|---|
| `g6.xlarge` | L4 | 24 GB | RNA-LM embedding + fine-tuning, CNNs. **The right default.** |
| `g6e.xlarge` | L40S | 48 GB | Co-folding (Boltz-2), bigger batches |
| `g5.xlarge` | A10G | 24 GB | Older, often better availability |
| `p4d/p5` | A100/H100 | 40–80 GB | Overkill here; poor availability |

For this task, **24 GB is enough**. RNA-FM is ~100M parameters; an 80-nt sequence is a trivial
context. The only VRAM-hungry step is co-folding, which is optional. Do not burn time chasing a
bigger instance.

## Cost discipline (if you're spending credits)

- On-demand Linux EC2 bills **while the instance is running** — including `pip install`, debugging and
  idle GPU time. Per-second, 60-second minimum.
- **Stop** an EBS-backed instance → compute billing stops, the disk persists and still bills (cheap).
  **Terminate** → root volume may be deleted. Stop, don't terminate, during dinner.
- A stopped instance may not get its GPU back on restart in a constrained region.
- Set a budget alert immediately. Budgets are **alerts, not hard caps**.
- Biggest saving: **pre-download weights at home** (`scripts/predownload.sh`), push them to S3 once,
  and pull from S3 on the instance. Never download 30 GB of checkpoints over venue wifi on
  hackathon time.

## Fallbacks, in priority order

1. **Your own machine, CPU** — M0, M2, feature engineering, evaluation, the design panel, the Streamlit
   demo. Genuinely sufficient for a large fraction of the plan.
2. **Google Colab** — free/Pro T4 or L4. Fine for RNA-LM embedding and small fine-tunes. No uptime
   guarantee; checkpoint to Drive constantly.
3. **Modal** — serverless GPU, pay per second, and the exact platform Anthropic's campaign ran on. The
   most agent-friendly option if you want Claude driving GPU jobs. Worth creating an account and
   running one hello-world GPU function **before** Dec 1.
4. **Lambda Labs / RunPod / Vast.ai** — cheap hourly GPUs, but environment provisioning eats hackathon
   hours. Only with a prebuilt Docker image.

## Claude credits

Separate from AWS, and the more differentiating resource. Plan for them deliberately:
see `05-llm-playbook.md` §3. Two concrete preparations before Dec 1:

- Draft `prompts/protocol.md` — your own campaign protocol prompt.
- Verify your Claude API key works with a tool-calling loop and that Claude Code can drive this repo.

## Pre-event checklist

- [ ] Confirm acceptance + both-day attendance in writing (the 23 Nov deadline has passed)
- [ ] Submit the consent form
- [ ] Join the Discord; confirm the team; consider recruiting an RNA specialist (teams are 2–5)
- [ ] Send the compute + data + external-models question above
- [ ] Run `scripts/predownload.sh` (Tier 1 + 2) at home on fast internet
- [ ] Run `scripts/smoke_test.py` — ViennaRNA, RNA-FM, CatBoost, torch+CUDA
- [ ] Run the synthetic-library dry run end to end (`scripts/make_synthetic_library.py`)
- [ ] Read Anthropic's released protocol prompt
- [ ] Create a Modal account and run one GPU function
- [ ] Pack: laptop, charger, **ethernet adapter**, phone hotspot as wifi fallback
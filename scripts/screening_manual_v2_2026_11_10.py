"""Stage-2 screening, round 2 (2026-11-10, after the Phase A audit).

KEY-BASED (no line indices): each decision names a unique title fragment; the
script resolves it to exactly one screening key and fails otherwise. It
(a) adds decisions for the 83 items that entered via stage-1 rule v2 or
    because they had no abstract, and
(b) revises some round-1 decisions after reading abstracts (audit finding 9),
    marking each revision explicitly.
Round-1 decisions (configs/screening_decisions.tsv) are otherwise kept.

Domain rule (now written into docs/search_log.md): application-domain papers
(medical, agriculture, driving, etc.) are EXCLUDED (E-DOM) because models,
data and attacks are not comparable to a controlled natural-image study,
EXCEPT when the title or abstract states an adversarial ViT-vs-CNN robustness
comparison; those are kept as RELATED (R-GEN-DOM / R-PATCH-DOM / R-OCC-DOM).
"""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEC = {"CORE": "CORE", "R": "RELATED", "CX": "CONTEXT", "E": "EXCLUDE"}

# (title fragment, code, note) -- fragment must match exactly one item
NEW = [
    ("comprehensive evaluation of convolutional neural networks: performance", "E-TOPIC", "CNN-only evaluation"),
    ("survey on methods of applying transformers to non-nlp", "E-TOPIC", "survey, general"),
    ("captionfool", "E-DOM", "image captioning"),
    ("svd-guided attention-aware adversarial attacks", "CX-ATK", "ViT-specific attack, cross-architecture evaluation; no abstract available (VERIFY)"),
    ("dpcm: a dual-path hybrid cnn-mamba", "E-DOM", ""),
    ("fastddhpose", "E-DOM", ""),
    ("fish-gcvt", "E-DOM", ""),
    ("how vit backdoors affect post-hoc", "E-OTHERATK", "backdoor"),
    ("neuroshield-vit", "CX-DEF", "no abstract available"),
    ("patch-based noise compression for adversarial attack against transformer-based visual tracking", "E-DOM", "tracking"),
    ("when compression meets corruption", "E-DOM", ""),
    ("non-metallic inclusions", "E-DOM", ""),
    ("abrasive belt wear", "E-DOM", ""),
    ("adversarial purification with one-step guided diffusion", "E-TOPIC", "purification defense"),
    ("adversarial translucent patch", "E-PHYS", "physical attack on detectors"),
    ("effective and resilient backdoor attack framework", "E-OTHERATK", "backdoor"),
    ("spatial robustness of dnns via natural and adversarial localized", "R-OCC-DOM", "semantic segmentation (driving); per web search summary: transformers robust to natural localized corruptions but vulnerable to adversarial ones, CNNs vice versa; arXiv 2504.01632; VERIFY from full text"),
    ("bibliography", "E-TOPIC", "not a paper"),
    ("cfformer", "E-DOM", ""),
    ("perceived density of large urban", "E-DOM", ""),
    ("current trends and frontiers", "E-TOPIC", "not identifiable as a research paper"),
    ("data augmentation with automated machine learning", "E-TOPIC", "augmentation survey, no robustness focus"),
    ("synergies of hybrid convolutional neural network and vision transformer", "E-TOPIC", "survey"),
    ("adulteration in liquids", "E-DOM", ""),
    ("model safety: adversarial defenses", "E-TOPIC", "book chapter, general"),
    ("pan-sharpening", "E-DOM", ""),
    ("query-efficient hard-label black-box attack against vision transformers", "CX-ATK", "black-box attack on ViTs"),
    ("damages in concrete structures", "E-DOM", ""),
    ("tg-mamba", "E-DOM", ""),
    ("vprws", "E-DOM", ""),
    ("vits as backbones", "E-TOPIC", ""),
    ("beat wideresnets on small scale datasets", "CX-AT", "adversarial training of ViT on CIFAR (l_inf), not patches; abstract read"),
    ("adversarial attacks and defenses in explainable artificial intelligence", "E-TOPIC", ""),
    ("dual stage black-box adversarial attack against vision transformer", "CX-ATK", ""),
    ("enhancing the robustness of vision transformers against adversarial attacks in medical imaging", "E-DOM", ""),
    ("clinically significant prostate cancer", "E-DOM", ""),
    ("git: towards generalist vision transformer", "E-TOPIC", ""),
    ("benign and malignant classification of breast ultrasound", "E-DOM", ""),
    ("limitations of adversarial training for robust image classification with convolutional", "E-TOPIC", "CNN-only adversarial training"),
    ("radap", "E-DOM", "face recognition patch defense"),
    ("robustness analysis of visual transformer based on adversarial attacks", "R-GEN", "FGSM-family attacks, ViT vs VGG16/ResNet18; abstract-only; venue quality unclear"),
    ("unseen adversaries: robust and generalized defense against adversarial patches", "CX-DEF", ""),
    ("typographic deceptions", "E-DOM", "vision-language models"),
    ("which model generated this image", "E-TOPIC", ""),
    ("survey of the vision transformers and their cnn-transformer based variants", "CX-SURVEY", ""),
    ("vision transformers robust to spurious correlations", "E-TOPIC", "spurious correlations"),
    ("cervixformer", "E-DOM", ""),
    ("crowdformer", "E-DOM", ""),
    ("randomized interlayer processing", "E-TOPIC", "defense method"),
    ("federated adversarial training with transformers", "E-TOPIC", ""),
    ("prelayernorm in patch embedding", "CX-ARCH", ""),
    ("reducing sensitivity to patch corruptions", "CX-TRAIN", "RSPC training method for ViTs; abstract read"),
    ("mecpformer", "E-DOM", ""),
    ("medvit", "E-DOM", ""),
    ("rethinking data augmentation for adversarial robustness", "CX-TRAIN", "augmentation and adversarial robustness; no abstract available (VERIFY)"),
    ("sequential architecture-agnostic black-box attack", "CX-ATK", ""),
    ("image mixing and deleting for data augmentation", "CX-TRAIN", "survey of mixing augmentations (CutMix family)"),
    ("transformer for object detection: review", "E-DOM", ""),
    ("unsupervised structure-from-motion", "E-DOM", ""),
    ("understanding and defending patched-based adversarial attacks", "CX-DEF", "ViT-only analysis and patch detection defense (ICML 2023); per web search summary; VERIFY on PMLR page"),
    ("adversarial patch attack on object detectors", "E-DOM", "detection"),
    ("diabetic retinopathy", "E-DOM", ""),
    ("edgevits", "E-TOPIC", "efficient architecture"),
    ("peripheral blood leukocytes", "E-DOM", ""),
    ("palgan", "E-DOM", ""),
    ("adversarial semantic contours", "E-PHYS", ""),
    ("towards efficient adversarial training on vision transformers", "CX-AT", ""),
    ("visually imperceptible adversarial patch attacks", "CX-ATK", ""),
    ("weakly supervised grounding for vqa", "E-DOM", ""),
    ("certified patch robustness via smoothed vision transformers", "CX-CERT", "abstract read"),
    ("transferable adversarial perturbations with minimum norm", "E-OTHERATK", ""),
    ("ibot", "E-TOPIC", ""),
    ("bias-based universal adversarial patch attack for automatic check-out", "E-PHYS", ""),
    ("big transfer (bit)", "E-TOPIC", "pretraining method"),
    ("patchattack: a black-box texture-based attack", "CX-ATK", "original TPA paper used by Bai et al.; title states black-box texture-based"),
    ("square attack: a query-efficient black-box", "CX-ATK", "black-box attack (relevant if a black-box arm is added)"),
    ("individual decisions of cnns via contrastive", "E-TOPIC", ""),
    ("deep heatmaps robust to partial occlusions", "E-DOM", ""),
    ("imagenet large scale visual recognition challenge", "E-TOPIC", "dataset"),
    ("microsoft coco", "E-TOPIC", "dataset"),
    ("visualizing and understanding convolutional networks", "E-TOPIC", ""),
    ("international conference on learning representations (iclr 2013)", "E-TOPIC", "not a paper (proceedings record)"),
    ("international conference on machine learning (icml-99)", "E-TOPIC", "not a paper (proceedings record)"),
]

# Revisions of round-1 decisions (audit finding 9/15); abstracts were read.
REVISE = [
    ("adversarial robustness of cnn vs transformer architectures for traffic sign", "R-GEN-DOM",
     "revised after audit: ViT-B/16 vs YOLOv8 l_p attacks on GTSRB; domain exception; abstract read"),
    ("adversarial robustness across cnn, vgg19, and vision transformer", "R-GEN-DOM",
     "revised after audit: chest X-ray, FGSM/I-FGSM, identical conditions; domain exception; abstract read"),
    ("comparing robustness by exploiting varying local features", "E-TOPIC",
     "kept EXCLUDE after audit: abstract is about rotation robustness only, not adversarial/patch"),
    ("vision transformers: the threat of realistic adversarial patches", "CX-ATK",
     "revised after audit: ViT patch attacks with physical-style transformations; physical design is outside our threat model; abstract read"),
    ("securing tiny transformer-based computer vision models", "R-PATCH-DOM",
     "revised after audit: object detection, Swin-T vs ConvNeXt-T, 'level playing field', real-world patches; abstract read"),
    ("remarkable resilience to gradient attacks", "CX-ATK",
     "revised after audit: apparent robustness via a differentiable front end; relevant to gradient-masking checks; title only (VERIFY)"),
    ("adversarial threats to vision transformers: evaluating robustness beyond cnns", "E-DUP",
     "revised after audit: reported by the audit as the journal version of arxiv:2106.03734 (kept as RELATED); VERIFY via arXiv journal-ref"),
]


def resolve(frag: str, items: dict[str, str]) -> str:
    hits = [k for k, t in items.items() if frag in t.lower()]
    if len(hits) != 1:
        raise SystemExit(f"fragment {frag!r} matched {len(hits)} items: {hits[:3]}")
    return hits[0]


def main() -> None:
    # current union of screening items (key -> title), incl. already-decided ones
    out = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts" / "build_screening.py"),
                          "--run-id", "2026-11-10", "--list-missing"],
                         capture_output=True, text=True, encoding="utf-8", check=True)
    missing = {l.split("\t")[0]: l.split("\t")[2] for l in out.stdout.splitlines() if "\t" in l}
    path = ROOT / "configs" / "screening_decisions.tsv"
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    decided = {r["key"]: r["title"] for r in rows}
    added = 0
    for frag, code, note in NEW:
        key = resolve(frag, missing)
        dec = "CORE" if code == "CORE" else DEC[code.split("-")[0]]
        rows.append({"key": key, "decision": dec, "reason": f"{code}: round 2; {note}".rstrip("; "),
                     "title": missing[key]})
        added += 1
    unresolved = set(missing) - {r["key"] for r in rows}
    if unresolved:
        raise SystemExit(f"{len(unresolved)} new items without decision: {sorted(unresolved)[:5]}")
    revised = 0
    for frag, code, note in REVISE:
        key = resolve(frag, decided)
        for r in rows:
            if r["key"] == key:
                old = f"{r['decision']} ({r['reason']})"
                r["decision"] = "CORE" if code == "CORE" else DEC[code.split("-")[0]]
                r["reason"] = f"{code}: {note}; round-1 was {old}"
                revised += 1
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["key", "decision", "reason", "title"], delimiter="\t",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"added={added} revised={revised} total={len(rows)}")


if __name__ == "__main__":
    main()

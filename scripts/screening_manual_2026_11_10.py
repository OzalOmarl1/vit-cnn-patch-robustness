"""Manual stage-2 screening decisions, run 2026-11-10 (Phase A).

Decisions were made by reading every title (and the abstract when the title
was not decisive). They are AI-assisted (see docs/ai_use_statement.md) and
must be reviewed by the project owner. The list is indexed by line number of
results/logs/screening_missing.tsv (produced by
`build_screening.py --list-missing`); for every non-EXCLUDE item a title
fragment is checked so that an index shift fails loudly.

Reason codes
  CORE      : directly overlapping with the planned study
  R-REC     : recipe/training-controlled ViT-vs-CNN robustness comparison (not patch)
  R-PATCH   : patch/token attacks comparing ViT and CNN (recipe not controlled)
  R-GEN     : general adversarial-robustness comparison of ViT and CNN
  R-OCC     : natural occlusion / patch-drop robustness of ViT vs CNN
  R-BENCH   : robustness benchmark over architectures and training methods
  R-ARCH    : architectural design changes that close a ViT-CNN robustness gap
  CX-ATK    : patch-attack method on ViTs (context for attack design)
  CX-DEF    : patch defense for ViTs (context only)
  CX-CERT   : certified patch defense (context only)
  CX-AT     : adversarial training recipes for ViTs (context)
  CX-TRAIN  : training recipe / augmentation / optimizer and robustness (context)
  CX-ARCH   : ViT architectural variants for robustness (context)
  CX-SURVEY : survey
  E-DOM     : other task or application domain (detection, segmentation, medical, etc.)
  E-TOPIC   : not about adversarial/patch robustness of ViT vs CNN
  E-OTHERATK: other threat (backdoor, efficiency, transferability methods, UAP)
  E-PHYS    : physical-world attack design (outside our threat model)
  E-DUP     : duplicate record
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DEC = {"CORE": "CORE", "R": "RELATED", "CX": "CONTEXT", "E": "EXCLUDE"}

# index: (reason_code, note, title_fragment_for_check)
MANUAL = {
    8: ("CX-DEF", "", "adaguard"),
    10: ("CX-ATK", "attacks attention-based ViT defenses", "adversarial decoys"),
    12: ("R-GEN", "abstract unavailable in OpenAlex; full text not read (VERIFY)", "adversarial threats to vision transformers"),
    19: ("R-GEN", "abstract-only; venue quality unclear; claims controlled comparison", "comparing vision transformers and convolutional"),
    36: ("CX-TRAIN", "patch-editing augmentation", "instructmixup"),
    37: ("CX-TRAIN", "optimizer choice changes robustness across architectures", "muon learns"),
    44: ("CX-CERT", "", "revisiting certified defense"),
    48: ("CX-ATK", "", "sparta"),
    49: ("CX-DEF", "", "strap-vit"),
    55: ("CX-TRAIN", "CutMix and robustness (segmentation)", "impact of cutmix"),
    68: ("CX-ATK", "possibly journal version of arxiv:2311.12914 (VERIFY)", "adversarial attention deficit"),
    69: ("CX-DEF", "", "adversarial image detection for vision transformers"),
    71: ("R-REC", "uses Bai et al. controlled training framework; black-box l_p attacks (Square, HSJA), not patches; abstract-only", "black-box query-limited"),
    77: ("R-GEN", "CIFAR-10; Gaussian-noise certification; abstract-only", "certified accuracy and robustness"),
    99: ("CX-DEF", "", "filtered-vit"),
    111: ("CX-AT", "", "mixup virtual adversarial training"),
    117: ("CX-DEF", "", "rect-vit"),
    133: ("CX-DEF", "", "vitprobe"),
    145: ("R-GEN", "abstract-only", "adversarial robustness of vision transformers versus"),
    147: ("R-OCC", "real-world occlusion benchmark", "partial object occlusion"),
    148: ("R-PATCH", "CIFAR-10/100, Tiny ImageNet, ImageNet; patch location; recipe control not mentioned; abstract-only (no arXiv version found)", "are vits weak against patch attacks"),
    154: ("R-GEN", "abstract-only", "comparative study of adversarial defenses"),
    168: ("CX-SURVEY", "", "how deep learning sees the world"),
    174: ("CX-ATK", "", "optimal transport based adversarial patch"),
    175: ("CX-ATK", "", "patch attacks on vision transformer via skip"),
    177: ("CX-DEF", "", "random entangled tokens"),
    180: ("CX-ARCH", "large-kernel ConvNets robustness", "extremely large kernel"),
    184: ("R-REC", "ViT design and training (augmentation) vs common corruptions; abstract-only", "role of vit design and training"),
    186: ("CX-ATK", "softmax underflow can cause gradient masking in ViT attacks: relevant to our attack validation", "towards understanding and improving adversarial robustness of vision"),
    190: ("CX-DEF", "", "vitguard"),
    193: ("R-BENCH", "ARES-Bench; ImageNet; l_p attacks and OOD", "comprehensive study on robustness of image classification"),
    196: ("R-GEN", "abstract unavailable; full text not read (VERIFY)", "are transformer-based models more robust than cnn-based"),
    197: ("CX-ATK", "", "attention deficit is ordered"),
    202: ("CX-DEF", "", "defending against universal patch attacks"),
    208: ("CX-DEF", "", "squeeze-and-excitation"),
    209: ("R-GEN", "adversarially trained architectures, CIFAR-10/ImageNette; possibly CVPR version of arxiv:2209.14105 (VERIFY)", "relationship between architectural design"),
    214: ("CORE", "architecture (ConvNeXt/Swin) x augmentation (Patch Mixing) for NATURAL patch occlusion; full text read", "hardwiring vit patch selectivity"),
    228: ("CX-ATK", "black-box patch attack", "query-efficient decision-based black-box patch"),
    229: ("CX-ATK", "position-agnostic patches; notes the grid-alignment assumption", "random position adversarial patch"),
    232: ("CX-CERT", "training choices for certified patch defenses", "revisiting image classifier training"),
    234: ("CX-ARCH", "", "scale-space tokenization"),
    245: ("CX-AT", "", "light recipe to train robust"),
    248: ("R-REC", "keeps each family's best recipe; OOD/calibration; no patch attacks; full text read", "impartial take"),
    250: ("R-ARCH", "OOD robustness; follow-up to Bai et al.", "can cnns be more robust"),
    253: ("R-GEN", "", "spectral perspective"),
    254: ("R-GEN", "adversarially trained architectures", "relationship between architecture and adversarially robust"),
    257: ("CX-ATK", "attention-targeting patch objective on ViTs", "give me your attention"),
    258: ("CX-AT", "", "data-augmented virtual adversarial training"),
    262: ("CORE", "aligned vs non-aligned patch positions; ImageNet; recipe not controlled; full text read", "interplay of adversarial robustness"),
    263: ("CORE", "Patch-Fool; official pretrained models (default recipes); full text read", "patch-fool"),
    266: ("CX-TRAIN", "", "tokenmix"),
    267: ("CX-CERT", "", "practical certifiable patch defense"),
    268: ("CX-ARCH", "", "towards robust vision transformer"),
    270: ("CX-ARCH", "theory of ViT adversarial robustness", "cauchy problem"),
    271: ("CX-CERT", "", "vip: unified certified"),
    274: ("R-GEN", "includes occlusion/patch-drop analyses", "vision transformers are robust learners"),
    276: ("CX-AT", "", "when adversarial training meets vision transformers"),
    278: ("R-GEN", "", "adversarial robustness comparison of vision transformer and mlp-mixer"),
    279: ("R-PATCH", "token (patch) attacks; transformers more sensitive than ResNets; abstract-only", "adversarial token attacks"),
    281: ("CORE", "recipe swap for patch robustness (TPA, black-box); ImageNet; full text read", "are transformers more robust than cnns"),
    282: ("CORE", "white-box patch attack; ResNet trained with DeiT recipe; aligned/non-aligned; full text read", "are vision transformers robust to patch perturbations"),
    284: ("CX-ATK", "black-box patch-wise attack on ViTs", "patch-wise adversarial removal"),
    285: ("CX-ARCH", "", "discrete representations"),
    286: ("CX-ARCH", "convolutional stem for ViT", "early convolutions"),
    287: ("CX-TRAIN", "training ViTs on small datasets (CIFAR-scale)", "efficient training of visual transformers"),
    290: ("R-OCC", "occlusion / patch drop ViT vs CNN", "intriguing properties"),
    293: ("R-GEN", "includes CIFAR-10 ViT with 4x4 patches", "on the adversarial robustness of vision transformers"),
    294: ("E-DUP", "earlier title of arxiv:2103.15670 (VERIFY)", "on the adversarial robustness of visual transformers"),
    295: ("R-GEN", "", "on the robustness of vision transformers to adversarial examples"),
    296: ("CX-CERT", "", "patchcensor"),
    298: ("CX-ARCH", "", "rethinking the design principles"),
    299: ("R-GEN", "", "reveal of vision transformers robustness"),
    300: ("R-BENCH", "architectures x training techniques; ImageNet; l_p only, no patch attacks; full text read", "robustart"),
    302: ("R-GEN", "", "understanding robustness of transformers"),
    303: ("CX-TRAIN", "sharpness-aware training changes ViT robustness", "without pre-training or strong data"),
}

# Excluded items (by index) with their reason codes. Every remaining index
# must appear in exactly one of MANUAL or EXCLUDED.
EXCLUDED = {
    "E-DOM": [1, 3, 4, 5, 7, 11, 13, 14, 15, 16, 17, 18, 20, 22, 23, 25, 29, 30, 32, 35, 38, 39, 41,
              43, 45, 46, 47, 50, 54, 56, 59, 60, 61, 62, 63, 64, 65, 70, 72, 73, 74, 75, 76, 78,
              79, 80, 81, 85, 87, 88, 91, 92, 93, 95, 96, 97, 100, 102, 104, 105, 106, 107, 109,
              110, 112, 113, 114, 115, 116, 119, 125, 127, 129, 130, 131, 132, 134, 135, 138, 143,
              144, 146, 151, 155, 156, 158, 162, 163, 164, 166, 173, 179, 181, 185, 192, 194, 200,
              201, 204, 205, 206, 211, 212, 213, 218, 219, 220, 222, 223, 224, 231, 233, 235, 236,
              238, 240, 247, 249, 260, 264, 265, 273, 283, 301],
    "E-TOPIC": [9, 21, 24, 26, 27, 28, 31, 33, 34, 42, 51, 52, 53, 58, 66, 82, 83, 84, 89, 90, 94,
                98, 103, 108, 118, 121, 122, 126, 136, 140, 142, 150, 153, 157, 159, 161, 165, 169,
                170, 171, 172, 176, 178, 183, 187, 188, 189, 191, 198, 207, 210, 215, 216, 217,
                221, 225, 226, 227, 230, 243, 246, 251, 252, 255, 259, 261, 272, 275, 277, 280,
                288, 291, 297, 304],
    "E-OTHERATK": [6, 40, 57, 67, 86, 101, 120, 123, 124, 139, 141, 149, 152, 160, 182, 195, 199,
                   203, 237, 239, 241, 242, 244, 256, 269, 289, 292],
    "E-PHYS": [2, 128, 137, 167],
}


def main() -> None:
    # utf-8-sig: the list was written by a PowerShell redirect, which adds a BOM
    lines = (ROOT / "results" / "logs" / "screening_missing.tsv").read_text(
        encoding="utf-8-sig").splitlines()
    rows = [l.split("\t") for l in lines if l.strip() and "\t" in l]
    n = len(rows)
    excl = {i: code for code, idx in EXCLUDED.items() for i in idx}
    both = set(excl) & set(MANUAL)
    assert not both, f"indices in both lists: {sorted(both)}"
    covered = set(excl) | set(MANUAL)
    missing = sorted(set(range(1, n + 1)) - covered)
    extra = sorted(covered - set(range(1, n + 1)))
    assert not missing and not extra, f"missing={missing} extra={extra}"
    out = []
    for i, (key, year, title) in enumerate(rows, 1):
        if i in MANUAL:
            code, note, frag = MANUAL[i]
            assert frag in title.lower(), f"index {i}: '{frag}' not in '{title}'"
        else:
            code, note = excl[i], "decided from title (manual read)"
        decision = DEC[code.split("-")[0]] if code != "CORE" else "CORE"
        out.append({"key": key, "decision": decision, "reason": f"{code}: {note}".rstrip(": "),
                    "title": title})
    path = ROOT / "configs" / "screening_decisions.tsv"
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["key", "decision", "reason", "title"], delimiter="\t",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    counts = {}
    for r in out:
        counts[r["decision"]] = counts.get(r["decision"], 0) + 1
    print(f"wrote {path.relative_to(ROOT)}: {n} decisions {counts}")


if __name__ == "__main__":
    main()

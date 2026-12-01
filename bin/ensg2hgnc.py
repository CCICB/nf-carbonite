#!/usr/bin/env python3
import os
import sys

import pandas as pd

# Usage
# python3 ensg2hgnc.py /path/to/gencode_v41_ensg_hgnc.csv /path/to/genes.results rnaseq_id
#
# Adds an HGNC gene_name column to an RSEM *.genes.results file by mapping the
# Ensembl gene_id against the supplied annotation table, writing *.named.genes.results.


def ensg2hgnc(csv_path, genes, rnaseq_id):
    filename = os.path.basename(genes).replace("genes", "named.genes")

    # annotation lookup
    anno = pd.read_csv(csv_path, sep=",", header=0)
    anno = anno[["gene_id", "gene_name"]].drop_duplicates()

    # RSEM gene expression table
    f = pd.read_csv(genes, sep="\t", float_precision="high", header=0)

    #  Match on a version-stripped key
    f["_gene_key"] = f["gene_id"].astype(str).str.replace(r"\.\d+$", "", regex=True)
    anno["_gene_key"] = (
        anno["gene_id"].astype(str).str.replace(r"\.\d+$", "", regex=True)
    )

    merge = f.merge(anno[["_gene_key", "gene_name"]], how="left", on="_gene_key")
    merge = merge.drop(columns=["_gene_key"])

    # Fall back to the Ensembl id wherever no HGNC name is available
    merge["gene_name"] = merge["gene_name"].fillna(merge["gene_id"])

    # put the gene_name  col first
    cols = ["gene_name"] + [c for c in merge.columns if c != "gene_name"]
    merge = merge[cols]

    merge.to_csv(filename, sep="\t", index=False, float_format="%.2f")


ensg2hgnc(sys.argv[1], sys.argv[2], sys.argv[3])

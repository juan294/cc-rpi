# Decision in a phase review

The importer received 31 rows after the previous run saved 100. Keep the previous rows only when the import was interrupted. A complete shorter result replaces them.

The reviewer interrupted a refresh after row 31 and read 100 rows through the list view. A complete run with the same 31 rows returned 31. The completion signal belongs to the importer. The view needs no comparison with the old count.

This fictional example belongs in the current review.

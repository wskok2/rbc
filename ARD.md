In a banking context, adopting a Medallion Architecture offers superior data consistency such as data quality, governance and analytics 
and lower maintenance costs compared to other complex architecture such as  Lambda Architecture. 

With the Bronze -> Silver -> Gold layers, it is easy to trace the lineage of data from source to the end.

The Bronze layer preserver the original form of source data, creating a complete audit trial. It is highly critical for banks's regularoty compliance and internal audit. Some examples are BNM regulatory reporting, Basel III reporting, IFRS 9 calculation and AMLA investigation.

Medallion also provide better data quality as data is progressively cleansed and validate in each stage.

Because of raw data is retained in Bronze layer, banks can rebuild downstream dataset whenever business rules or regulatory requirements changes, eg New IFRS 9 methodology, new customer segmentation, updated risk classifications.

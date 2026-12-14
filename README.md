Konecranes OTD Simulation Platform

A prototype dashboard built for a multidisciplinary innovation project with Konecranes at Metropolia University of Applied Sciences (spring 2026).

The problem

Konecranes measures supplier performance with On-Time Delivery (OTD). In the current purchasing system there is no field for recording why a delivery was late, so every delay is counted as the supplier's fault, even when it was caused by a freight forwarder, by Konecranes' own processes or by force majeure. This makes the OTD figures less accurate and supplier evaluations less fair.

The proposed solution

Our team proposed a delay-cause classification framework:

Was the material ready on time? If not, the delay is a supplier delay.
Was transport arranged and executed on time? If not, the delay is a Konecranes delay.
Did the delay occur during transit? If so, the delay is a logistics delay.

Responsibility is then checked against the Incoterm (FCA, DAP, DDP), and a reason code is recorded in SAP.

What this app does

The app simulates 90 days of purchase orders from four suppliers and compares the current method with the proposed one:

OTD% trendline for the current and proposed methods, shown separately or side by side
Delivery accuracy by supplier, with a filter to drill down into one supplier
Root-cause breakdown of delays
Colour-coded risk alerts for suppliers that need attention, with a suggested action
Audit logs that can be filtered by action and downloaded as CSV

The data is simulated. It does not contain any real Konecranes data.

My role

I was the process designer in a four-person team. I designed the classification framework, created mock-ups of the reason-code field in the SAP purchase order screen and built this simulation app with AI-assisted coding.

Run it locally
pip install -r requirements.txt
streamlit run streamlit_app.py

Built with Python, Streamlit, pandas and Plotly.

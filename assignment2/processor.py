from __future__ import annotations

import os
import numpy as np
import pandas as pd

from typing import Dict, List, Tuple
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Paragraph, Table, SimpleDocTemplate, Image, TableStyle, XPreformatted

from .logger import Logger


class OrderProcessor:
    """Handles parsing, cleaning, and transforming order datasets."""
    DISCOUNT_THRESHOLD = 500

    def __init__(self) -> None:
        self.original_data = None # df
        self.valid_format = False # bool (if original_data is valid format)
        self.cleaned_data = None
        self.invalid_data = None
        self.processed_data = None
        self.summarized_data = None
        self.logger = None

    def process_data_file(self, input_path: str) -> Bool:
        """
        Take csv or txt file and convert it into a valid pandas table with processed summary.
        Arguments:
            input_path: str = path of csv or txt file
        Returns:
            Bool: if the process was successful or not
        """
        # set up logger
        self.logger = Logger(
            module_name=__name__, 
            date=datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y%m%d_%H%M%S"))

        # reset: clear other variables
        self.valid_format = False 
        self.original_data = None
        self.cleaned_data = None
        self.invalid_data = None
        self.processed_data = None
        self.summarized_data = None

        # perform actions on csv file
        self._parse_data_file(input_path)
        self._validate_table()
        self._clean_data()
        self._log_errors()
        self._process_data()
        self._summarize_data()
        return

    def _parse_data_file(self, input_path: Path) -> None:
        """
        Reads csv or txt file and converts to pandas data table
        Arguments:
            input_path: str = path to the file
        Return:
            None
        """
        print("Parsing data...")

        # create bad row handler
        def handle_bad_line(line):
            message = f"Error ExtraData occured while parsing the input file in the following row:\n\t{line}\n"
            self.logger.error(message)
            return None

        # parse file
        self.original_data = pd.read_csv(
            input_path, 
            sep="|",
            on_bad_lines=handle_bad_line,
            engine="python"
        )

        # finished
        print("    Done.")
        return

    def _validate_table(self) -> None:
        """
        Validates the imported table has the correct headers.
        Arguments:
            None
        Return:
            None
        """
        print("Validating data...")
        if self.original_data is None:
            print("  No validated data to clean. Returning...")
            return

        # column names should be EXACTLY ... in order
        expected_columns = [
            "OrderID",
            "CustomerName",
            "ProductName",
            "Quantity",
            "UnitPrice",
            "OrderDate"
        ]
        if list(self.original_data.columns) != expected_columns:
            self.original_data = None
            print("  Parsed data not valid format. Returning...")
        else: 
            self.valid_format = True
        
        # finished
        print("    Done.")
        return

    def _clean_data(self):
        """
        Cleans the data: ensures rows with empty cells are removed and that every cells follows all the rules of the columns,
        Arguements:
            None
        Returns:
            None
        """
        print("Cleaning data...")
        if (self.original_data is None) or (not self.valid_format): 
            print("  No validated data to clean. Returning...")
            return

        df = self.original_data.copy()
        df["Errors"] = ""

        # remove any rows that have NaN
        nan_rows = df[df.isna().any(axis=1)]
        df = df.dropna()

        # OrderID must be a string that starts with ORD followed by numbers
        valid_order_id = df["OrderID"].astype(str).str.match(r"^ORD\d+$")
        df.loc[~valid_order_id, "Errors"] += " InvalidOrderID"

        # CustomerName must be a string
        valid_customer = df["CustomerName"].apply(lambda x: isinstance(x, str))
        df.loc[~valid_customer, "Errors"] += " InvalidCustomer"

        # ProductName must be a string
        valid_product = df["ProductName"].apply(lambda x: isinstance(x, str))
        df.loc[~valid_product, "Errors"] += " InvalidProduct"

        # Quantity must be a positive integer
        quantity = pd.to_numeric(df["Quantity"], errors="coerce")
        valid_quantity = (quantity.notna() & (quantity > 0) & (quantity % 1 == 0))
        df.loc[~valid_quantity, "Errors"] += " InvalidQuantity"

        # UnitPrice must be a positive 
        price = pd.to_numeric(df["UnitPrice"], errors="coerce")
        valid_price = (price.notna() & (price > 0))
        df.loc[~valid_price, "Errors"] += " InvalidPrice"

        # OrderDate must be a valid yyyy-mm-dd format after the year 1900
        dates = pd.to_datetime(
            df["OrderDate"],
            format="%Y-%m-%d",
            errors="coerce"
        )
        valid_date = (dates.notna() & (dates.dt.year > 1900))
        df.loc[~valid_date, "Errors"] += " InvalidDate"

        # Remove any invalid rows
        valid_rows = (
            valid_order_id & valid_customer
            & valid_product & valid_quantity
            & valid_price & valid_date
        )
        df.loc[valid_rows, "Errors"] = "None"

        # Save bad data first
        self.invalid_data = df[~valid_rows].copy()

        # Save good data along with any type casting/coersions
        df["CustomerName"] = df["CustomerName"].str.strip()
        df["ProductName"] = df["ProductName"].str.strip()
        df["Quantity"] = quantity
        df["UnitPrice"] = price
        df.loc[valid_price, "UnitPrice"] = np.floor(df.loc[valid_price, "UnitPrice"] * 100) / 100 # UnitPrice will be rounded down to nearest cent
        df["OrderDate"] = dates
        self.cleaned_data = df[valid_rows].drop(columns=["Errors"]).copy()

        # finished
        print("    Done.")
        return 

    def _log_errors(self):
        if self.invalid_data is None:
            print("No invalid data to log!")
        else:
            print("Logging malformed data...")
            for index, row in self.invalid_data.iterrows():
                data = "|".join([str(value) for value in row][:-1])
                errors = str(row.iloc[-1])
                error_count = len(errors.split(" "))
                error_message = f"Error{'s' if error_count > 1 else ''}{errors} occured while parsing the input file in the following row:\n\t{data}\n"
                self.logger.error(error_message)
            print("    Done.")
    
    def _process_data(self):
        """
        Processes the data and added extra columns (Subtotal, Discounts, and Total)
        Arguments: 
            None
        Returns:
            None
        """
        print("Processing data...")
        if self.cleaned_data is None: 
            print("  No cleaned data to process. Returning...")
            return
        df = self.cleaned_data.copy()

        # Create subtotal column
        df["Subtotal"] = df["Quantity"] * df["UnitPrice"]

        # Create discount column
        df["Discount"] = 0.0
        discount_eligible = df["Subtotal"] > self.DISCOUNT_THRESHOLD
        df.loc[discount_eligible, "Discount"] = np.floor(df.loc[discount_eligible, "Subtotal"] * 0.1 * 100) / 100

        # Create total columm
        df["Total"] = df["Subtotal"] - df["Discount"]
        df["Total"] = np.floor(df["Total"] * 100) / 100
        
        self.processed_data = df

        # finished
        print("    Done.")
        return

    def _summarize_data(self):
        """
        Generates a summary report grouped by customer showing: customer name, number of orders, total items purchased, gross total, discount amount, and net total.
        Arguments:
            None
        Returns:
            Pandas DataFrame: summarized report of processed data
        """
        print("Generating summary report...")
        if self.processed_data is None: 
            print("  No processed data to summarize. Returning...")
            return 
        
        # aggregate data properly
        df = self.processed_data.copy()
        df = df.groupby("CustomerName", as_index=False).agg({
            "OrderID": "count",
            "Quantity": "sum",
            "Subtotal": "sum",
            "Discount": "sum",
            "Total": "sum"
        })

        # rename the columns appropriately
        df = df.rename(columns={
            "CustomerName": "Customer Name",
            "OrderID": "No. of Orders",
            "Quantity": "Total Items Purchased",
            "Subtotal": "Gross Total",
            "Discount": "Discount Amount",
            "Total": "Net Total"
        })

        # create a grand total row
        totals = {
            "Customer Name": "GRAND TOTAL",
            "No. of Orders": df["No. of Orders"].sum(),
            "Total Items Purchased": df["Total Items Purchased"].sum(),
            "Gross Total": df["Gross Total"].sum(),
            "Discount Amount": df["Discount Amount"].sum(),
            "Net Total": df["Net Total"].sum()
        }
        df = pd.concat([df, pd.DataFrame([totals])], ignore_index=True)

        # Format the price columns properly (2 levels of precision)
        df["Gross Total"] = df["Gross Total"].map("${:.2f}".format)
        df["Discount Amount"] = df["Discount Amount"].map("${:.2f}".format)
        df["Net Total"] = df["Net Total"].map("${:.2f}".format)

        # finished 
        self.summarized_data = df
        print("    Done.")
        return
    
    def generate_report(self):
        """
        Generates a summary report grouped by customer showing: customer name, 
        number of orders, total items purchased, gross total, discount amount, 
        and net total, and is written to an output file
        """
        print("Generating report...")
        if self.processed_data is None:
            print("    No summarized data to report on. Call process_data_file() first.")
            return
        
        try:
            # Create PDF
            date = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y%m%d_%H%M%S")
            output_file = f"report_{date}.pdf"
            doc = SimpleDocTemplate(
                output_file, 
                pagesize=letter,
                rightMargin=20*mm,
                leftMargin=20*mm,
                topMargin=20*mm,
                bottomMargin=20*mm)
            styles = getSampleStyleSheet()
            story = []

            # create logo for header
            logo_path = "assets/logo.png"
            try:
                logo = Image(logo_path, width=70*mm, height=20*mm)
            except Exception as e:
                print(f"ERROR GRABBING IMAGE: {e}")
                logo = Paragraph("<b>FedStack</b>", styles["Title"])
            
            
            # create address for header
            company_info = XPreformatted(
                'FedStack\n123 Market Street\nSan Francisco, CA 91234\n+1 (111) 123-9876',
                styles["Normal"]
            )

            # create header
            header = Table([[logo, company_info]], colWidths=[100*mm, 60*mm])
            header.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), "TOP")
            ]))

            story += [header, Spacer(1, 20)]

            # create title
            title = Paragraph("<b>INVOICE SUMMARY REPORT</b>", styles["Title"])

            story += [title, Spacer(1, 10)]

            # create invoice info for body
            df = self.processed_data.copy()
            df["OrderDate"] = pd.to_datetime(df["OrderDate"])
            most_recent_date = df["OrderDate"].max().strftime("%Y-%m-%d")
            today_date = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")
            invoice_info = [
                ['Invoice No:', f"INV-{str(abs(hash(date)))[:10]}"], # hash today's datetime and get the first 10 digits to "randomize" invoice number for demo
                ["Data from:", most_recent_date],
                ["Date created:", today_date]
            ]

            # create user info for body
            user_info = XPreformatted(
                "Dylan Chan\nSoftware Engineer\nFedStack",
                styles["Normal"]
            )

            # create body
            left = Table(invoice_info, colWidths=[70,70])
            right = Table([[Paragraph("User info:", styles["Normal"]), user_info]], colWidths=[70,120])
            body = Table([[left, right]], colWidths=[90*mm, 90*mm])
            body.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP')
            ]))

            story += [body, Spacer(1, 30)]

            # create summary table 
            df = self.summarized_data.copy()
            summarized_data = [df.columns.tolist()] + df.values.tolist()
            summary_table = Table(summarized_data, hAlign="CENTER")
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#333333')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
                ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ]))

            story += [summary_table, Spacer(1, 80)]
            
            # finished - save to this directory
            cwd = os.getcwd()
            module_dir = Path(__file__).parent
            os.chdir(module_dir)
            try:
                doc.build(story)
            except Exception as e:
                print(f"catch {e}")
            os.chdir(cwd)
            print("    Done.")
        except Exception as e:
            print(f"    Error generating report. {e}")
            print(self.processed_data["OrderDate"].tolist())

        return

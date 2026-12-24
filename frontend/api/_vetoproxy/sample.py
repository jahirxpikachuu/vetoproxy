"""A made-up filing, so anyone can try VetoProxy without a ticker or a PDF."""

SAMPLE = {
    "company": "Danube Freight Corp. (made-up company)",
    "source": "Sample filing",
    "proposals": [
        {"title": "Raise the CEO's total pay by 15%", "type": "executive_pay", "description": "Increases base salary and annual bonus.", "value": 15, "independent": None, "board_seats": None},
        {"title": "Raise the CFO's total pay by 6%", "type": "executive_pay", "description": "Increases base salary.", "value": 6, "independent": None, "board_seats": None},
        {"title": "Elect Nora Szabo to the board", "type": "board_election", "description": "Independent nominee who sits on two boards.", "value": None, "independent": True, "board_seats": 2},
        {"title": "Elect Viktor Hale to the board", "type": "board_election", "description": "Former executive who sits on six boards.", "value": None, "independent": False, "board_seats": 6},
        {"title": "Publish a yearly climate report", "type": "climate", "description": "Shareholder proposal asking for emissions figures.", "value": None, "independent": None, "board_seats": None},
        {"title": "Reappoint the outside auditor", "type": "auditor", "description": "Ratifies the accounting firm for another year.", "value": None, "independent": None, "board_seats": None},
        {"title": "Merge with Oakline Shipping", "type": "merger", "description": "Combines the two companies in a share swap.", "value": None, "independent": None, "board_seats": None},
    ],
}

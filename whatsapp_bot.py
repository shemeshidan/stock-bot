from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import yfinance as yf

app = Flask(__name__)

def analyze_stock(symbol):
    try:
        stock = yf.Ticker(symbol)
        info = stock.info

        name   = info.get('longName', symbol)
        price  = info.get('currentPrice', None)
        change = info.get('regularMarketChangePercent', 0)
        high52 = info.get('fiftyTwoWeekHigh', None)
        low52  = info.get('fiftyTwoWeekLow', None)

        if not price:
            return f"לא מצאתי מידע על {symbol}. בדוק שהסימול נכון."

        msg = f"📊 *{name}* ({symbol})\n"
        msg += f"מחיר נוכחי:    ${price}\n"
        msg += f"שינוי היום:    {change:.2f}%\n"
        msg += f"שיא 52 שבועות: ${high52}\n"
        msg += f"שפל 52 שבועות: ${low52}\n"

        if price and high52 and low52:
            rang = high52 - low52
            if rang > 0:
                position = (price - low52) / rang * 100
                if position <= 33:
                    msg += f"\n🟢 מחיר נמוך ({position:.0f}%) — יכול להיות הזדמנות קנייה"
                elif position <= 66:
                    msg += f"\n🟡 מחיר בינוני ({position:.0f}%) — כדאי לעקוב ולהמתין"
                else:
                    msg += f"\n🔴 מחיר גבוה ({position:.0f}%) — כדאי להיזהר מרכישה עכשיו"

        return msg

    except Exception as e:
        return f"שגיאה בטעינת הנתונים. נסה שוב."


@app.route("/whatsapp", methods=["POST"])
def whatsapp():
    incoming = request.form.get("Body", "").strip().upper()
    resp = MessagingResponse()
    msg = resp.message()

    if incoming:
        msg.body(analyze_stock(incoming))
    else:
        msg.body("שלח סימול מניה לניתוח — לדוגמה: AAPL, TSLA, MSFT")

    return str(resp)


if __name__ == "__main__":
    app.run(debug=True, port=5000)

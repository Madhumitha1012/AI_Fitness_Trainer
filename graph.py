import pandas as pd
import matplotlib.pyplot as plt

def show_daily_graph():
    try:
        df = pd.read_csv("workout.csv")

        # Convert time column
        df['time'] = pd.to_datetime(df['time'])
        df['date'] = df['time'].dt.date

        # Group by date and exercise
        grouped = df.groupby(['date', 'exercise'])['reps'].max().unstack()

        # Fill missing values with 0
        grouped = grouped.fillna(0)

        # Plot graph
        grouped.plot(kind='bar')

        plt.title("Daily Workout Progress")
        plt.xlabel("Date")
        plt.ylabel("Reps")

        plt.legend(title="Exercise")
        plt.xticks(rotation=30)

        plt.tight_layout()
        plt.show()

    except Exception as e:
        print("Error:", e)
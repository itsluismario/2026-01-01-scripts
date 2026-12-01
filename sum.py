# docs 

# libraries
import click 

# custom funcions

# command line arguments

def sum(x, y):
    return x +  y

@click.command()
@click.option('--num1', type=int) # change argument to option and num1 to --num1
@click.option('--num2', type=int) # change argument to option and num2 to --num2
def main(num1, num2):
    print(sum(num1, num2))

if __name__ == "__main__":
    main()



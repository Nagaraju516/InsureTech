package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class MyPoliciesPage extends BasePage {
    private static final By SEARCH_INPUT = By.cssSelector("input[aria-label='Search policies']");
    private static final By BUY_NEW_BTN = By.linkText("Buy New Policy");

    public MyPoliciesPage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/my-policies");
    }

    public void searchPolicy(String keyword) {
        type(SEARCH_INPUT, keyword);
    }

    public boolean hasBuyNewPolicyLink() {
        return !driver.findElements(BUY_NEW_BTN).isEmpty();
    }
}

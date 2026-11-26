package com.example.coalawebbackend.api.education;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.*;
import org.springframework.stereotype.Component;

@Component
public class EducationJson {
    private final ObjectMapper mapper = new ObjectMapper().findAndRegisterModules();
    public String write(Object value) {
        try { return mapper.writeValueAsString(value); }
        catch (Exception error) { throw new IllegalStateException("Cannot encode education data", error); }
    }
    public Map<String, Object> object(String value) {
        try { return mapper.readValue(value, new TypeReference<LinkedHashMap<String, Object>>() {}); }
        catch (Exception error) { throw new IllegalStateException("Cannot decode education data", error); }
    }
    public List<EducationDtos.Week> weeks(String value) {
        try { return mapper.readValue(value, new TypeReference<List<EducationDtos.Week>>() {}); }
        catch (Exception error) { throw new IllegalStateException("Cannot decode education lessons", error); }
    }
}
